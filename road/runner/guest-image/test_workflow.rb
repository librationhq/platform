require 'yaml'

workflow_path = ARGV.fetch(0)
workflow = YAML.safe_load(File.read(workflow_path))
trigger = workflow.fetch('on')
expected_paths = ['.github/workflows/runner-guest-image.yml', 'road/runner/guest-image/selection.json']
raise 'expected only the two protected push paths' unless trigger == {'push' => {'branches' => ['main'], 'paths' => expected_paths}}
raise 'expected explicit job permissions only' unless workflow.fetch('permissions').empty?
job = workflow.fetch('jobs').fetch('protected-arm64-image')
raise 'wrong builder or budget' unless job.fetch('runs-on') == 'ubuntu-26.04-arm' && job.fetch('timeout-minutes') == 45
raise 'wrong job permissions' unless job.fetch('permissions') == {'contents' => 'read'}
conditions = job.fetch('if').delete_prefix('${{').delete_suffix('}}').split('&&').map(&:strip)
raise 'wrong protected route' unless conditions == ["github.event_name == 'push'", "github.repository == 'librationhq/platform'",
  'github.event.repository.private', "github.ref == 'refs/heads/main'", 'github.ref_protected']
steps = job.fetch('steps')
raise 'expected one credential step' unless steps.count { |step| step.fetch('env', {}).key?('PLATFORM_BUILDER_GIT_ACCESS') } == 1
raise 'expected unpersisted checkout credential' unless steps.first.fetch('with').fetch('persist-credentials') == false
upload = steps.find { |step| step['id'] == 'image' }.fetch('with')
raise 'expected an immutable content-bound artifact name' unless upload['name'] ==
  'libration-guest-image-${{ github.sha }}-${{ github.run_attempt }}-${{ steps.build.outputs.inner_sha256 }}'
raise 'expected the five fixed inner files' unless upload.fetch('path').lines.map { |path| File.basename(path.strip) } ==
  ['kernel.img', 'initrd.img', 'root.raw.zst', 'build.json', 'provision.json']
puts 'Protected product workflow shape passed'
