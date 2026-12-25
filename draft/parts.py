from pathlib import Path
folder=Path(__file__).parent/'CarrierParts.pretty'
folder.mkdir(exist_ok=True)
def make(name,w,h,points,diam,drill):
    lines=[f'(footprint "{name}" (version 20241229) (generator "pcbnew") (layer "F.Cu") (attr through_hole)']
    for layer,margin in [('F.SilkS',0),('F.CrtYd',.5)]:
        x=w/2+margin
        y=h/2+margin
        if layer=='F.CrtYd': y=max(y,max(abs(v) for _,_,v in points)+diam/2+.3)
        lines.append(f'(fp_rect (start {-x} {-y}) (end {x} {y}) (stroke (width 0.12) (type default)) (fill no) (layer "{layer}"))')
    for n,x,y in points:
        shape='rect' if n==1 else 'circle'
        lines.append(f'(pad "{n}" thru_hole {shape} (at {x} {y}) (size {diam} {diam}) (drill {drill}) (layers "*.Cu" "*.Mask"))')
    lines.append(')')
    (folder/(name+'.kicad_mod')).write_text('\n'.join(lines))
# Top view. Left JP1 8..1 and right JP2 1..8. Numbers match LF:U2.
make('Driver_SF11',20.32,20.32,[(n,x,round((i-3.5)*2.54,2))
    for x,row in [(-7.62,[1,2,3,7,8,10,9,4]),(7.62,[11,14,13,6,15,16,12,5])]
    for i,n in enumerate(row)],1.7,1)
make('Buck_Wired',24,18,[(1,-4,-11),(2,4,-11),(3,-4,11),(4,4,11)],2.5,1.25)
