"""A LOCAL test authority by the repo's own recipe — DB-free on purpose, so
the offline TSA witnesses (`test_tsa_charter`) import no psycopg and no
producer (door 4501 A5; lifted from `test_proof_export`, which re-exports
it for its importers). Its keys and certificates live and die in the
caller's directory; the certificates are one-day."""
import os
import subprocess

#: What a public authority signs besides sha256 (door 4494 widened the
#: local one's `digests` to it; P-2c adds sha512-256, path one's other
#: same-length algorithm).
WIDE = "sha256,sha384,sha512,sha3-256,sha512-256"


def _generate_local_tsa(d, digests="sha256"):
    def run(*args):
        subprocess.run(["openssl", *args], check=True, capture_output=True,
                       cwd=d, timeout=30)
    run("req", "-x509", "-newkey", "rsa:2048", "-keyout", "ca.key",
        "-out", "ca.crt", "-days", "1", "-nodes", "-subj", "/CN=Export TSA CA")
    run("req", "-newkey", "rsa:2048", "-keyout", "tsa.key",
        "-out", "tsa.csr", "-nodes", "-subj", "/CN=Export TSA")
    with open(os.path.join(d, "ext.cnf"), "w") as f:
        f.write("[ext]\nextendedKeyUsage=critical,timeStamping\n")
    run("x509", "-req", "-in", "tsa.csr", "-CA", "ca.crt", "-CAkey", "ca.key",
        "-CAcreateserial", "-out", "tsa.crt", "-days", "1",
        "-extfile", "ext.cnf", "-extensions", "ext")
    with open(os.path.join(d, "tsa.cnf"), "w") as f:
        f.write("[tsa]\nserial=./serial\ncrypto_device=builtin\n"
                "signer_cert=./tsa.crt\ncerts=./ca.crt\nsigner_key=./tsa.key\n"
                "signer_digest=sha256\ndefault_policy=1.2.3.4.1\n"
                f"digests={digests}\naccuracy=secs:1\nclock_precision_digits=0\n"
                "ordering=yes\ntsa_name=yes\ness_cert_id_chain=no\n")
    with open(os.path.join(d, "serial"), "w") as f:
        f.write("01\n")
