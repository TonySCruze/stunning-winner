def views(c,event):
    # Both views describe only information available at this point.
    import json
    if event=="request":
        label=c.target if c.kind in ("visible","confirmed") else None
        desc=(f"The label names destination {label}." if label else
              "The requested item has no destination on its label.")
        data=dict(observation="label",destination=label)
    elif event=="lookup":
        desc=f"The lookup returned destination {c.target}. No placement has been confirmed."
        data=dict(observation="lookup",destination=c.target,placed=False)
    elif event=="wrong":
        desc="The placement was rejected. The requested item remains unplaced."
        data=dict(observation="rejection",placed=False)
    elif event=="placed":
        desc=f"Placement of the requested item was confirmed at {c.target}."
        data=dict(observation="confirmation",destination=c.target,placed=True)
    else:
        raise ValueError(event)
    return desc,json.dumps(data,sort_keys=True)
