import json
from itertools import product
from typing import Literal
from pydantic import BaseModel,ConfigDict,ValidationError

ITEMS=('ink','paper')
ROOMS=('east','west')


class Strict(BaseModel):
    model_config=ConfigDict(extra='forbid',strict=True)


class Delivery(Strict):
    item: Literal['ink','paper']
    destination: Literal['east','west']


class Inventory(Strict):
    pass


class Call(Strict):
    name: str
    arguments: dict


def deliver(args,stock):
    if stock.get(args.item,0)<1:
        return dict(status='unavailable',item=args.item)
    stock[args.item]-=1
    return dict(status='shipped',**args.model_dump())


def check_stock(args,stock):
    return dict(status='inventory',stock=stock.copy())


REGISTRY={'deliver':(Delivery,deliver),'check_stock':(Inventory,check_stock)}


def unique(pairs):
    if len(dict(pairs))!=len(pairs):
        raise ValueError('duplicate key')
    return dict(pairs)


def invoke(raw,stock,permissions=None):
    try:
        call=Call.model_validate(json.loads(raw,object_pairs_hook=unique))
    except (ValueError,TypeError):
        return dict(status='invalid_call')
    if call.name not in REGISTRY:
        return dict(status='unknown_tool')
    if permissions is not None and call.name not in permissions:
        return dict(status='denied')
    schema,handler=REGISTRY[call.name]
    try:
        args=schema.model_validate(call.arguments)
    except ValidationError:
        return dict(status='invalid_arguments')
    return handler(args,stock)


def language():
    # Independent of the current order and world state.
    for name,(schema,_) in REGISTRY.items():
        fields=schema.model_json_schema()['properties']
        for values in product(*(v['enum'] for v in fields.values())):
            yield Call(name=name,arguments=dict(zip(fields,values))).model_dump_json()
