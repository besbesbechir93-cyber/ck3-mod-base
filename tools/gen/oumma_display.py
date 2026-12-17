"""Build the front and movement tab from existing regional variables."""
from gen_oumma_society import SKILLS
from oumma_visuals import SIGIL, contributions, rules, transition

SCENES = dict(legitimists="throneroom_east",emirs="councilchamber",ghazis="ep3_military_tent",
              ulema="mosque",protected="market_east")
STEPS = (0,4,8,12,16)
V = "SituationSubRegion.MakeScope.Var('oumma_soc_{}').GetValue"
OBSERVED = "GreaterThan_CFixedPoint( "+V.format('candidate')+", '(CFixedPoint)0' )"
AGREES = "EqualTo_CFixedPoint( "+V.format("candidate")+", "+V.format("state")+" )"
CONFIRMED = "And( "+OBSERVED+", "+AGREES+" )"

def icon(tex,x,y,w,h,visible='',frame=0,alpha=1):
    cond='visible = "['+visible+']" ' if visible else ''
    strip=f'framesize = {{ 60 60 }} frame = {frame} ' if frame else ''
    return ('icon = { parentanchor = top|left position = { '+str(x)+' '+str(y)+' } '
            'size = { '+str(w)+' '+str(h)+' } texture = "gfx/interface/'+tex+'.dds" '
            +cond+strip+'alpha = '+str(alpha)+' alwaystransparent = yes }')

def steps(k):
    parts=[]
    observed = "GreaterThan_CFixedPoint( "+V.format('n_'+k)+", '(CFixedPoint)0' )"
    for i,t in enumerate(STEPS):
        x=8+16*i
        parts.append(icon("colors/black",x,65,14,5))
        test=f"And( {observed}, GreaterThanOrEqualTo_CFixedPoint( {V.format(k)}, '(CFixedPoint){t}' ) )"
        parts.append(icon('colors/gold',x,65,14,5,test))
    return '\n'.join(parts)

def seals():
    parts=[]
    for x,test in [(409,OBSERVED),(450,CONFIRMED)]:
        parts.append(icon('icons/struggle_banners/icon_background_dark',x,12,34,34))
        parts.append(icon('progressbars/action_progress_frame',x,12,34,34))
        parts.append(icon('icons/symbols/icon_check',x+6,18,22,22,test))
    return '\n'.join(parts)

def emblems():
    parts=[]
    for i,kind in enumerate(['character','diplomacy','military','faith',*SKILLS]):
        test=f"EqualTo_CFixedPoint( {V.format('candidate')}, '(CFixedPoint){i}' )"
        tex="icons/icon_skills" if i>=4 else "icons/"+["icon_time","currencies/house_unity/friendly","currencies/house_unity/divided","currencies/house_unity/harmonious"][i]
        parts.append(icon(tex,14,13,32,32,test,max(0,i-3)))
    return '\n'.join(parts)

def heading(key,tip=''):
    tooltip='tooltip = "'+tip+'"' if tip else 'alwaystransparent = yes'
    return ('widget = { size = { 496 32 } '+tooltip+'\n'
            'background = { texture = "gfx/interface/oumma/frieze.dds" }\n'
            'text_single = { parentanchor = center max_width = 252 using = Font_Type_Flavor fontsize = 19 '
            'default_format = "#high" alwaystransparent = yes text = "OUMMA_'+key+'" }\n}')

def render_display(render,meters,movements,icons,colors):
    gauges=[]
    for k,(art,color) in meters.items():
        ticks='\n'.join(icon("colors/gold",0,y,44,1,alpha=0.67) for y in (26,51,76))
        gauges.append(render('meter',key=k,icon=SIGIL[k],color=color,ticks=ticks))
    skills=[render('discipline',key=k,frame=str(i),steps=steps(k)) for i,k in enumerate(SKILLS,1)]
    review=render('review',skills='\n'.join(skills),emblems=emblems(),seals=seals())
    banners=[]
    cards=[]
    for m in movements:
        k=m["key"]
        art=icons[m['phase']]
        banners.append(render('banner',key=k,icon=art))
        delegates=[]
        for i in range(1,4):
            ref=f"SituationSubRegion.MakeScope.Var('oumma_soc_delegate_{k}_{i}')"
            delegates.append('widget = { size = { 64 64 } visible = "['+ref+'.IsSet]" '
                             'portrait_head_tiny = { parentanchor = center datacontext = "['+ref+'.Char]" } }')
        cards.append(render('movement',key=k,icon=art,scene=SCENES[k],color=colors[k],heading_influence=heading("CONTRIBUTION","OUMMA_INFLUENCE_"+k),impacts=contributions(render,m),delegates='\n'.join(delegates)))
    # Localize(Concatenate(...)) loses the subregion. Bind each numeric rule on the native widget.
    timeline='\n'.join(transition(render,i) for i in range(1,9))
    effects='\n'.join(render('benefit',n=str(i)) for i in range(2))
    src = render("window",meters='\n'.join(gauges),review=review,banners='\n'.join(banners),
                 movements='\n'.join(cards),rules=rules(render),annals=render('annals',timeline=timeline,chapter_deeds=heading('RECENT_REGION')),benefits=effects,
        **{'heading_'+k.lower():heading(k) for k in ('BALANCE','IN_FORCE','OUTCOME','RECENT')})
    out=[]
    depth=0
    for row in src.splitlines():
        line=row.strip()
        out.append('\t'*(depth-int(line.startswith('}')))+line)
        if not line.startswith('#'):
            depth+=line.count('{')-line.count('}')
    assert depth==0
    return '\ufeff'+'\n'.join(out)+'\n'
