require 'yaml'

workflow_path = ARGV.fetch(0)
workflow = YAML.safe_load(File.read(workflow_path))
trigger = workflow.fetch('on')
expected_paths = ['road/runner/guest-image/selection.json']
raise 'expected only the protected selection push path' unless trigger == {'push' => {'branches' => ['main'], 'paths' => expected_paths}}
raise 'expected explicit job permissions only' unless workflow.fetch('permissions').empty?
job = workflow.fetch('jobs').fetch('protected-arm64-image')
raise 'wrong builder or budget' unless job.fetch('runs-on') == 'ubuntu-26.04-arm' && job.fetch('timeout-minutes') == 45
raise 'wrong job permissions' unless job.fetch('permissions') == {'contents' => 'read'}
conditions = job.fetch('if').delete_prefix('${{').delete_suffix('}}').split('&&').map(&:strip)
raise 'wrong protected route' unless conditions == ["github.event_name == 'push'", "github.repository == 'librationhq/platform'",
  'github.event.repository.private', "github.ref == 'refs/heads/main'", 'github.ref_protected']
steps = job.fetch('steps')
package = steps.first
raise 'install the pinned Ubuntu package before source or actions run' unless package.keys.sort ==
  %w[name run working-directory] && package['working-directory'] == '/' && package['run'].lines.map(&:strip) == [
    'apt=(/usr/bin/sudo -n /usr/bin/apt-get -o Dir::Etc::sourcelist=/etc/apt/sources.list.d/ubuntu.sources -o Dir::Etc::sourceparts=-)',
    '"${apt[@]}" -o APT::Update::Error-Mode=any update',
    '"${apt[@]}" --yes --no-remove --no-install-recommends install mmdebstrap=1.5.7-3',
  ]
raise 'only system package installation uses sudo' if steps.drop(1).any? { |step| step['run'].to_s.match?(/\bsudo\b/) }
raise 'expected one credential step' unless steps.count { |step| step.fetch('env', {}).key?('PLATFORM_BUILDER_GIT_ACCESS') } == 1
raise 'expected unpersisted checkout credential' unless steps.fetch(1).fetch('with').fetch('persist-credentials') == false
upload = steps.find { |step| step['id'] == 'image' }.fetch('with')
raise 'expected an immutable content-bound artifact name' unless upload['name'] ==
  'libration-guest-image-${{ github.sha }}-${{ github.run_attempt }}-${{ steps.build.outputs.inner_sha256 }}'
raise 'expected the five fixed inner files' unless upload.fetch('path').lines.map { |path| File.basename(path.strip) } ==
  ['kernel.img', 'initrd.img', 'root.raw.zst', 'build.json', 'provision.json']
puts 'Protected product workflow shape passed'
