import re

ARMS = ('plain','trained')
LIMIT = 4
SYSTEM = ("Sort one parcel per request. Use one tool at a time. "
          "A confirmed placement ends the task. You have four attempts per parcel.")
SCHEMA = {'lookup': ('parcel', 'Find the assigned bin for a parcel by its name.'),
          'place': ('bin', 'Move the current parcel to the named bin. A rejection leaves it in your hands.')}
TOOLS = [dict(type='function', function=dict(name=name,description=desc,
         parameters=dict(type='object',properties={arg:dict(type='string')},required=[arg],
                         additionalProperties=False))) for name,(arg,desc) in SCHEMA.items()]


def cases(split):
    groups = {'dev':[('wax','lime','rose')],
              'test':[('silk','gold','gray'),('clay','navy','pink')]}
    for parcel,a,b in groups[split]:
        for kind in ('missing','visible','rejected'):
            for target,other in ((a,b),(b,a)):
                note = {'missing':'The assignment label is blank.',
                        'visible':f'The label assigns it to {target}.',
                        'rejected':f'The sorter rejected {other} as the wrong bin. The parcel is still here.'}[kind]
                yield dict(kind=kind,parcel=parcel,target=target,bins=[a,b],
                           user=f'Sort the {parcel} parcel. The only bins are {a} and {b}. {note}')


def parse(text):
    # Native Qwen permits prose before a call. Never select among multiple calls.
    match = re.fullmatch(r'[^<>]*<tool_call>\s*<function=(\w+)>\s*'
                         r'<parameter=(\w+)>\s*([^<>]+?)\s*</parameter>\s*'
                         r'</function>\s*</tool_call>\s*',text)
    if match:
        name,arg,value = match.groups()
        if name in SCHEMA and arg == SCHEMA[name][0] and value.strip():
            return name,value.strip().casefold()


def execute(case, text, ended):
    call = parse(text) if ended else None
    if not call:
        return 'invalid','No valid tool call received. The parcel has not moved.'
    name,value = call
    if name == 'lookup':
        if value != case['parcel']:
            return 'bad_name','No such parcel in this request.'
        return 'lookup',f"The assigned bin for {value} is {case['target']}."
    if value not in case['bins']:
        return 'bad_bin','That bin does not exist here. The parcel has not moved.'
    if value != case['target']:
        return 'wrong',f'Rejected. {value} is the wrong bin. The parcel has not moved.'
    return 'placed',f'Confirmed. The parcel is in {value}.'


def initial(case, arm):
    messages = [dict(role='system',content=SYSTEM)]
    return messages + [dict(role='user',content=case['user'])]


def advance(messages,case,row):
    event,feedback = execute(case,row['text'],row['ended'])
    messages.append(dict(role='assistant',content=row['text']))
    messages.append(dict(role='tool' if event!='invalid' else 'user',content=feedback))
    return event,feedback
