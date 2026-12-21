"""Pure planning prototype; no allocation, printing or motion."""
def plan(asset, template, parts, notes=""):
    if not isinstance(asset,str) or not asset.strip(): raise ValueError("asset")
    if not isinstance(notes,str): raise ValueError("notes")
    if not isinstance(parts,list) or len(set(parts))!=len(parts) or any(not isinstance(x,str) or not x or x=="body" for x in parts): raise ValueError("parts")
    if template=="four_door_fridge" and len(parts)!=4: raise ValueError("four doors required")
    fixed=["TL","TR","ML","MR","BL","BR"] if template=="four_door_fridge" else ["TL","BR"]
    markers=[dict(part="body",role="fixed",position=x,tag_id=None,transform=None) for x in fixed]
    if template in ("curtain","unknown_device"): markers=[]
    else:
        for part in parts:
            markers.extend(dict(part=part,role="moving",position=x,tag_id=None,transform=None) for x in ("TL","BR"))
    return dict(asset=asset,template=template,notes=notes,geometry=None,markers=markers,status="DRAFT_UNVERIFIED",action_allowed=False,print_allowed=False)
