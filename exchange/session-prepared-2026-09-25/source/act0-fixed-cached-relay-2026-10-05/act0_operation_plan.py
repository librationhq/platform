"""Source-only exact command templates for one independently reviewed PR306 stage.
Calling this preparation function is not execution/approval and requires separate authority.
No status or approval record is produced; native IDs have one fixed post-create slot.
"""
IMAGE='sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'


def literal_plan(cfg, binding):
    prefix=[cfg['docker'],'--config',cfg['client_config_root'],'--host',cfg['docker_host']]
    commands=[]
    def add(name,*args,cwd=None):
        commands.append({'name':str(len(commands)+1).zfill(4)+'-'+name,'argv':prefix+list(args),
                         'env':cfg['native_env'],'cwd':cfg['task_root']if cwd is None else cwd})
    if cfg['control']=='stream-acquisition-failure':
        add('stream-acquisition-cut','image','inspect',IMAGE)
        return commands # stream acquisition fails before Popen; no native/container command launched
    if cfg['control']=='acquisition-failure':
        add('acquisition-cut','image','inspect',IMAGE,cwd=cfg['captures']+'/absent-acquisition-cwd')
        return commands
    if cfg['control']=='capture-failure':
        add('capture-cut','image','inspect',IMAGE)
        return commands
    profile=binding['profile']
    add('absence','container','ls','--all','--no-trunc','--filter','name=^/'+cfg['container']+'$','--format','{{json .}}')
    add('image','image','inspect',IMAGE)
    args=['create','--pull=never','--platform','linux/arm64','--name',cfg['container'],
          '--label','libration.act0.run='+cfg['run_id'],'--label','libration.act0.generation='+cfg['generation'],'--network','none']
    if profile['kind']=='EXPLICIT_PERL':
        args+=['--user',profile['user'],'--entrypoint',profile['entrypoint'],'--cap-drop','ALL','--security-opt','no-new-privileges']
        if profile['readonly']:args+=['--read-only']
    for path in profile['tmpfs']:args+=['--tmpfs',path]
    env=binding['container_env']if profile['kind']=='EXPLICIT_PERL'else ['POSTGRES_PASSWORD=test']
    for value in env:args+=['--env',value]
    args+=[IMAGE,*profile['command']]
    add('create',*args);add('created-inspect','container','inspect','{OWNED_ID}')
    if cfg['control']=='occupied-container':
        add('absence','container','ls','--all','--no-trunc','--filter','name=^/'+cfg['container']+'$','--format','{{json .}}')
    if cfg['purpose']=='SQL_CAPABILITY':
        add('server-start','start','{OWNED_ID}')
        add('server-running','container','inspect','{OWNED_ID}')
        add('server-ready','exec','{OWNED_ID}','pg_isready','-U','postgres')
        add('running-inspect','container','inspect','{OWNED_ID}')
        add('running-inspect','container','inspect','{OWNED_ID}')
        add('server-stop','exec','--user',binding['sql_service_role']['user'],'{OWNED_ID}','pg_ctl','-D',cfg['pgdata'],'stop','-m','fast','-w','-t',str(cfg['bounds']['command_seconds']))
    else:
        add('attached','start','-a','{OWNED_ID}')
        if cfg['purpose']=='BYTE_CAPABILITY'and cfg['control']!='diagnostic-failure':add('running-inspect','container','inspect','{OWNED_ID}')
    if cfg['control'] in ('reset','refused-connect','nonzero-child','broken-pipe','occupied','diagnostic-failure','interrupted-recovery'):
        add('fault-retirement-inspect','container','inspect','{OWNED_ID}')
        add('fault-remove','container','rm','{OWNED_ID}')
        add('fault-retired-absence','container','ls','--all','--no-trunc','--filter','id={OWNED_ID}','--format','{{json .}}')
        return commands # only separately authorized, proved-closed original-handle road
    add('retirement-inspect','container','inspect','{OWNED_ID}')
    add('remove','container','rm','{OWNED_ID}')
    add('retired-absence','container','ls','--all','--no-trunc','--filter','id={OWNED_ID}','--format','{{json .}}')
    return commands
