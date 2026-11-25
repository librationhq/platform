import CryptoKit
import Darwin
import Foundation
@preconcurrency import Virtualization

private let mebibyte = 1024 * 1024
private let receiptSize = 8 * mebibyte
private let receiptHeader = Data("LIBRATION-VM-1\n".utf8)

private struct Refusal: Error {
    let message: String
    init(_ message: String) { self.message = message }
}

private func permitsOnlyModeBits(_ fd: Int32) -> Bool {
    if let acl = acl_get_fd_np(fd, ACL_TYPE_EXTENDED) {
        acl_free(UnsafeMutableRawPointer(acl))
        return false
    }
    return errno == ENOENT
}

private func privateDirectory(_ path: String) throws -> Int32 {
    let fd = open(path, O_RDONLY | O_DIRECTORY | O_NOFOLLOW_ANY | O_CLOEXEC)
    var info = stat()
    guard fd >= 0, fstat(fd, &info) == 0, info.st_uid == geteuid(),
          info.st_mode & 0o777 == 0o700, permitsOnlyModeBits(fd) else {
        if fd >= 0 { close(fd) }
        throw Refusal("expected a private 0700 directory owned by the runner")
    }
    return fd
}

private func requireNonAdminRunner() throws {
    let uid = getuid()
    guard uid != 0, uid == geteuid(), let admins = getgrnam("admin") else {
        throw Refusal("run requires a verified non-admin runner account")
    }
    let adminGID = admins.pointee.gr_gid
    var user = [UInt8](repeating: 0, count: MemoryLayout<uuid_t>.size)
    var group = user
    var isAdmin: Int32 = 1
    guard mbr_uid_to_uuid(uid, &user) == 0, mbr_gid_to_uuid(adminGID, &group) == 0,
          mbr_check_membership(user, group, &isAdmin) == 0, isAdmin == 0 else {
        throw Refusal("run requires a verified non-admin runner account")
    }
}

private func removeJob(_ slot: Int32, at url: URL) throws {
    var info = stat()
    if fstatat(slot, "job", &info, AT_SYMLINK_NOFOLLOW) != 0 {
        if errno == ENOENT { return }
        throw Refusal("cannot inspect slot for stale work")
    }
    let job = try privateDirectory(url.path)
    defer { close(job) }
    for name in ["kernel.img", "initrd.img", "root.raw", "input.raw", "receipt.raw"] {
        if unlinkat(job, name, 0) != 0 && errno != ENOENT {
            throw Refusal("cannot remove previous job files")
        }
    }
    guard unlinkat(slot, "job", AT_REMOVEDIR) == 0 else {
        throw Refusal("cannot empty the slot")
    }
}

private struct DiskSource {
    let path: String
    let sha256: String
    let disk: Bool
    let maximum: Int
    let label: String

    func clone(into directory: Int32, file: String, under url: URL, writable: Bool = false) throws {
        let source = open(path, O_RDONLY | O_NOFOLLOW_ANY | O_NONBLOCK | O_CLOEXEC)
        defer { if source >= 0 { close(source) } }
        var info = stat()
        guard source >= 0, fstat(source, &info) == 0, info.st_mode & S_IFMT == S_IFREG,
              info.st_mode & 0o222 == 0, info.st_nlink == 1 else {
            throw Refusal("\(label) is not a sealed regular file")
        }
        guard info.st_size > 0, info.st_size <= maximum, !disk || info.st_size % 512 == 0 else {
            throw Refusal("\(label) has an invalid size")
        }
        guard fclonefileat(source, directory, file, UInt32(CLONE_NOOWNERCOPY)) == 0 else {
            throw Refusal("cannot clone \(label) on the slot volume")
        }
        let snapshot = url.appendingPathComponent(file)
        let handle = try FileHandle(forReadingFrom: snapshot)
        defer { try? handle.close() }
        var digest = SHA256()
        while let block = try handle.read(upToCount: mebibyte), !block.isEmpty {
            digest.update(data: block)
        }
        let actual = digest.finalize().map { String(format: "%02x", $0) }.joined()
        guard actual == sha256 else { throw Refusal("\(label) digest mismatch") }
        if writable && fchmod(handle.fileDescriptor, 0o600) != 0 {
            throw Refusal("cannot set private writable disk mode")
        }
    }
}

private struct Options {
    private static let usage = """
        usage: libration-job-vm capability
               libration-job-vm check SLOT ASSETS KERNEL_SHA INITRD_SHA ROOT_SHA INPUT INPUT_SHA
               libration-job-vm run SLOT ASSETS KERNEL_SHA INITRD_SHA ROOT_SHA INPUT INPUT_SHA OUTPUT_DIR SECONDS
        """

    let slot: URL
    let sources: [DiskSource]
    let output: String?
    let timeout: UInt32

    init(_ args: [String]) throws {
        switch args.first {
        case "check" where args.count == 8:
            output = nil
            timeout = 120
        case "run" where args.count == 10:
            guard args[8].hasPrefix("/"), let seconds = UInt32(args[9]), (1...1800).contains(seconds) else {
                throw Refusal(Self.usage)
            }
            output = args[8]
            timeout = seconds
        default:
            throw Refusal(Self.usage)
        }
        guard [args[1], args[2], args[6]].allSatisfy({ $0.hasPrefix("/") }),
              [args[3], args[4], args[5], args[7]].allSatisfy({ digest in
                  digest.utf8.count == 64 && digest.utf8.allSatisfy {
                      (48...57).contains($0) || (97...102).contains($0)
                  }
              }) else {
            throw Refusal(Self.usage)
        }

        slot = URL(fileURLWithPath: args[1], isDirectory: true)
        let assets = URL(fileURLWithPath: args[2], isDirectory: true)
        sources = [
            DiskSource(path: assets.appendingPathComponent("kernel.img").path, sha256: args[3],
                       disk: false, maximum: 256 * mebibyte, label: "kernel image"),
            DiskSource(path: assets.appendingPathComponent("initrd.img").path, sha256: args[4],
                       disk: false, maximum: 1024 * mebibyte, label: "initrd image"),
            DiskSource(path: assets.appendingPathComponent("root.raw").path, sha256: args[5],
                       disk: true, maximum: 24 * 1024 * mebibyte, label: "root image"),
            DiskSource(path: args[6], sha256: args[7], disk: true, maximum: 2 * 1024 * mebibyte,
                       label: "input"),
        ]
    }
}

@MainActor private final class Guest: NSObject, @preconcurrency VZVirtualMachineDelegate {
    let vm: VZVirtualMachine
    private var completion: CheckedContinuation<Void, Error>?

    init(_ config: VZVirtualMachineConfiguration) {
        vm = VZVirtualMachine(configuration: config)
        super.init()
        vm.delegate = self
    }

    func run() async throws {
        try await withCheckedThrowingContinuation { completion in
            self.completion = completion
            vm.start { result in
                if case .failure = result {
                    self.finish(.failure(Refusal("Virtualization could not start the guest")))
                }
            }
        }
    }

    private func finish(_ result: Result<Void, Error>) {
        let waiting = completion
        completion = nil
        waiting?.resume(with: result)
    }

    func guestDidStop(_ virtualMachine: VZVirtualMachine) {
        finish(.success(()))
    }

    func virtualMachine(_ virtualMachine: VZVirtualMachine, didStopWithError error: any Error) {
        finish(.failure(Refusal("Virtualization reported that the guest stopped with an error")))
    }
}

@MainActor private func configuration(at job: URL) throws -> VZVirtualMachineConfiguration {
    let boot = VZLinuxBootLoader(kernelURL: job.appendingPathComponent("kernel.img"))
    boot.initialRamdiskURL = job.appendingPathComponent("initrd.img")
    boot.commandLine = "root=/dev/vda rw rootwait"
    let config = VZVirtualMachineConfiguration()
    config.bootLoader = boot
    config.cpuCount = 2
    config.memorySize = UInt64(4 * 1024 * mebibyte)
    config.networkDevices = []
    config.socketDevices = []
    config.directorySharingDevices = []
    config.serialPorts = []
    config.entropyDevices = [VZVirtioEntropyDeviceConfiguration()]
    config.storageDevices = try [("root.raw", false), ("input.raw", true), ("receipt.raw", false)].map { name, ro in
        let disk = try VZDiskImageStorageDeviceAttachment(url: job.appendingPathComponent(name), readOnly: ro,
                                                          cachingMode: .automatic, synchronizationMode: .full)
        return VZVirtioBlockDeviceConfiguration(attachment: disk)
    }
    return config
}

private func extractReceipt(_ url: URL) throws -> (Int32, Data) {
    let handle = try FileHandle(forReadingFrom: url)
    defer { try? handle.close() }
    let offset = receiptHeader.count
    // Fixed binary fields keep guest text out of launcher messages and command syntax.
    guard let receipt = try handle.read(upToCount: receiptSize + 1), receipt.count == receiptSize,
          receipt.starts(with: receiptHeader), receipt[offset] <= 1 else {
        throw Refusal("missing or malformed candidate guest receipt")
    }
    let first = offset + 5
    let count = receipt[(offset + 1)..<first].reduce(0) { ($0 << 8) | Int($1) }
    guard count > 0, count <= receiptSize - first else {
        throw Refusal("candidate guest receipt length is outside its buffer")
    }
    return (Int32(receipt[offset]), receipt.subdata(in: first..<(first + count)))
}

@MainActor private func execute(_ options: Options) async throws -> Int32 {
    let slot = try privateDirectory(options.slot.path)
    defer { close(slot) }
    let target = try options.output.map(privateDirectory)
    defer { if let target { close(target) } }
    let artifact = "candidate.log"
    if let target {
        var info = stat()
        guard fstatat(target, artifact, &info, AT_SYMLINK_NOFOLLOW) != 0, errno == ENOENT else {
            throw Refusal("candidate evidence path is not fresh")
        }
    }
    let lock = openat(slot, ".vm.lock", O_CREAT | O_RDWR | O_NOFOLLOW | O_CLOEXEC | O_NONBLOCK, 0o600)
    defer { if lock >= 0 { close(lock) } }
    var lockInfo = stat()
    guard lock >= 0, fstat(lock, &lockInfo) == 0, lockInfo.st_mode & S_IFMT == S_IFREG,
          lockInfo.st_mode & 0o777 == 0o600, lockInfo.st_uid == geteuid(), lockInfo.st_nlink == 1,
          permitsOnlyModeBits(lock) else {
        throw Refusal("expected a private slot lock")
    }
    guard flock(lock, LOCK_EX | LOCK_NB) == 0 else { throw Refusal("slot already in use") }

    let url = options.slot.appendingPathComponent("job", isDirectory: true)
    try removeJob(slot, at: url)
    guard mkdirat(slot, "job", 0o700) == 0 else { throw Refusal("cannot allocate a fresh job") }
    let outcome: Result<(Int32, Data)?, Error>
    do {
        outcome = .success(try await executeInJob(options, at: url))
    } catch {
        outcome = .failure(error)
    }
    try removeJob(slot, at: url)
    let receipt = try outcome.get()
    guard let target else {
        print("job-vm: preflight passed")
        return 0
    }
    guard let (verdict, data) = receipt else { throw Refusal("missing candidate guest receipt") }

    let fd = openat(target, artifact, O_CREAT | O_EXCL | O_WRONLY | O_NOFOLLOW | O_CLOEXEC, 0o600)
    guard fd >= 0 else { throw Refusal("candidate evidence path is not fresh") }
    do {
        let handle = FileHandle(fileDescriptor: fd, closeOnDealloc: true)
        try handle.write(contentsOf: data)
        try handle.synchronize()
        try handle.close()
    } catch {
        _ = unlinkat(target, artifact, 0)
        throw Refusal("could not save candidate evidence")
    }
    print("job-vm: candidate evidence saved")
    return verdict
}

@MainActor private func executeInJob(_ options: Options, at url: URL) async throws -> (Int32, Data)? {
    let job = try privateDirectory(url.path)
    defer { close(job) }
    let files = ["kernel.img", "initrd.img", "root.raw", "input.raw"]
    for (source, file) in zip(options.sources, files) {
        try source.clone(into: job, file: file, under: url, writable: file == "root.raw")
    }
    let fd = openat(job, "receipt.raw", O_CREAT | O_EXCL | O_RDWR | O_NOFOLLOW | O_CLOEXEC, 0o600)
    guard fd >= 0 else { throw Refusal("could not allocate candidate evidence buffer") }
    let sized = ftruncate(fd, off_t(receiptSize))
    close(fd)
    guard sized == 0 else { throw Refusal("could not size candidate evidence buffer") }
    let config = try configuration(at: url)
    guard options.output != nil else { return nil }
    guard VZVirtualMachine.isSupported else { throw Refusal("Virtualization is unavailable") }
    try config.validate()
    let guest = Guest(config)
    try await guest.run()
    guard guest.vm.state == .stopped else { throw Refusal("the guest did not reach the stopped state") }
    return try extractReceipt(url.appendingPathComponent("receipt.raw"))
}

@main private struct JobVM {
    @MainActor static func main() async {
        let args = Array(CommandLine.arguments.dropFirst())
        if args == ["capability"] {
            let supported = VZVirtualMachine.isSupported
            print("job-vm: Apple Virtualization supported=\(supported)")
            exit(supported ? 0 : 70)
        }
        do {
            let options = try Options(args)
            if options.output != nil { try requireNonAdminRunner() }
            umask(0o077)
            // A signal ends the host process before it can report a verdict. The next
            // holder of the slot lock discards any interrupted work before preparing.
            var interrupts = sigset_t()
            sigemptyset(&interrupts)
            for number in [SIGALRM, SIGTERM, SIGINT, SIGHUP] {
                signal(number, SIG_DFL)
                sigaddset(&interrupts, number)
            }
            pthread_sigmask(SIG_UNBLOCK, &interrupts, nil)
            alarm(options.timeout)
            exit(try await execute(options))
        } catch {
            let message = (error as? Refusal)?.message ?? "virtual machine preparation or execution failed"
            FileHandle.standardError.write(Data("job-vm: \(message)\n".utf8))
            exit(70)
        }
    }
}
