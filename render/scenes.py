"""Vector illustrations for the thirteen stories on the front page."""

SKIES = {
    "cold": ("#748b96", "#e4d3b8"),
    "dust": ("#c28e66", "#f4db9e"),
    "sea": ("#82aab4", "#e3d1aa"),
    "hall": ("#3b4056", "#a46b76"),
    "rain": ("#586f80", "#a5b9bd"),
}

DEFS = """
<circle id="head" r="4"/>
<path id="walker" d="M0 1q5 0 6 11l-4 1 4 11H2l-4-8-4 8h-4l5-12h-4Q-6 2 0 1Z"/>
<path id="ripples" d="M11 53h27m9 0h15m29 0h23m46 0h60M4 61h33m9 0h48m12 0h15m35 0h31m13 0h32M24 70h40m12 0h23m21 0h80m11 0h20"/>
<g id="drum">
  <path d="M-15 0h30v24q0 4-15 4t-15-4z" fill="currentColor"/>
  <path d="M-14 19q14 5 28 0m-28-14q14 5 28 0" fill="none" stroke="#342e2c" opacity=".45"/>
  <ellipse rx="15" ry="4" fill="#f4dfb9"/><path d="M-5 0h10" stroke="#433633" stroke-width="2"/>
</g>
<g id="suv">
  <path d="M0 8l7-3 8-9h23l10 10 9 2v11H0z" fill="#373d3e"/>
  <path d="M15 0h22l7 7H9z" fill="#a8b6ab"/><path d="M28-1v9" stroke="#373d3e" stroke-width="2"/>
  <path d="M1 10h7m40 1h7" stroke="#fae0a0" stroke-width="2"/>
  <circle cx="11" cy="19" r="5" fill="#222627"/><circle cx="46" cy="19" r="5" fill="#222627"/>
</g>
""" + "".join(
    f'<linearGradient id="sky-{name}" x2="0" y2="1" gradientUnits="objectBoundingBox">'
    f'<stop stop-color="{top}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>'
    for name, (top, bottom) in SKIES.items()
)


def person(x, y, color, scale=1):
    return (f'<g transform="translate({x} {y}) scale({scale})" fill="{color}">'
            '<use href="#head" y="-4"/><use href="#walker"/></g>')


def crowd(people):
    return "".join(person(*figure) for figure in people)


SCENES = {
    "dam": ("cold", """
      <path d="M0 48q37-11 71 0t80-4 89 4v28H0Z" fill="#4c666c"/>
      <path d="M0 42h13V30h12v13h12V23h14v20h8V33h15v10h9V30h10v13h9v-8h15v14H0z" fill="#3d494b"/>
      <path d="M42 31h5m-5 5h5m16 2h6m17 0h4M17 34h4" stroke="#e5b779" stroke-width="1.4"/>
      <path d="M104 43l96 8 31-6-6 13-26 8-95-11z" fill="#ccc1a3"/>
      <path d="M104 43l96 8 31-6m-127 8l96 9 26-7" fill="none" stroke="#333e3e" stroke-width="2"/>
      <path d="M120 46v8m15-7v8m15-7v9m15-7v8m15-6v8m15-7v8" stroke="#736f61" stroke-width="4"/>
      <use href="#ripples" stroke="#e2cc9d" opacity=".48"/>
      <path d="M12 9l38 9m54 3l54 10m29-21l44 15" stroke="#e5c296" stroke-width="1.4" opacity=".7"/>
      <path d="M45 14l17 3-5 2-8 1zm72-6l15 3-4 2-8 1zm28 19l27 6-3 2-21-3z" fill="#412e2d"/>
    """),
    "marbles": ("dust", """
      <circle cx="171" cy="30" r="18" fill="#f8dfa1"/>
      <path d="M0 49q56-12 102-1t138-4v32H0z" fill="#a78861"/>
      <path d="M0 27l65-12 48 17H0z" fill="#8e4538"/><path d="M8 31v40m87-40v34" stroke="#654c3e" stroke-width="3"/>
    """ + crowd([(111, 35, "#5e5246", .9), (128, 33, "#79463d", 1),
                   (147, 37, "#454e49", .9), (165, 34, "#87544d", 1),
                   (186, 36, "#58404c", .9), (207, 32, "#4f6154", 1.05),
                   (226, 38, "#735347", .9)]) + """
      <path d="M0 58h116v17H0z" fill="#6c5242"/>
      <use href="#drum" x="28" y="48" color="#a8423e"/><use href="#drum" x="62" y="48" color="#53695b"/>
      <use href="#drum" x="96" y="48" color="#3f626e"/>
      <path d="M37 29l17 7 8-1 3 4-11 4-21-7z" fill="#553b35"/>
      <circle cx="63" cy="43" r="2.5" fill="#f9f0d8" stroke="#6c5242"/>
    """),
    "droneboat": ("sea", """
      <path d="M0 38l63-17 40 15 53 8H0z" fill="#a58c69"/>
      <path d="M0 42h240v34H0z" fill="#3b6f79"/><use href="#ripples" stroke="#add2cb" opacity=".55"/>
      <path d="M133 67l44-14 63-20v43H98z" fill="#aa8562"/>
      <path d="M133 67l44-14 63-20" fill="none" stroke="#e5d9b0" stroke-width="2"/>
      <path d="M81 51l44-3 22 7-14 9h-44z" fill="#292f35"/>
      <path d="M102 47l9-7h19l5 8-10 4z" fill="#786e62"/>
      <path d="M113 40v-7h9m5 8v-9" fill="none" stroke="#292f35" stroke-width="2"/>
      <path d="M38 14l16 5 18 1-7 3-14 1-8 6-6-1 4-6-17-1-3-4 15 1z" fill="#34424c"/>
      <path d="M17 20H6m8 3H2" stroke="#f2d9ac" opacity=".8"/>
    """),
    "port": ("dust", """
      <path d="M0 47h240v29H0z" fill="#486d76"/><use href="#ripples" stroke="#cbd4b8" opacity=".5"/>
      <path d="M0 43l75-5 45 12h95v9H87L0 52z" fill="#514e49"/>
      <path d="M14 40V22h29v18m-27-17l18-9 13 9M58 43V31h18m1 0v12m-16-5h15M152 48V21l33-12m-33 12l29 3v12" fill="none" stroke="#514e49" stroke-width="3"/>
      <path d="M214 9l-83 36" stroke="#f9edca" stroke-width="5" opacity=".8"/>
      <path d="M161 28l-17 5-12 9 16-4z" fill="#9c3733"/>
      <path d="M123 48l-5-12 9 5 5-13 2 13 12 4-12 3-3 8-5-7z" fill="#e6a354"/>
    """),
    "tanker": ("sea", """
      <path d="M0 40h240v36H0z" fill="#3d6b76"/><use href="#ripples" stroke="#b3d2c7" opacity=".55"/>
      <path d="M101 42c0-10-12-14-17-12-6-6 2-11 8-13-6-6 2-13 12-12 14-5 30 0 22 7 16 3 11 12-1 16l-13 14z" fill="#555353" opacity=".83"/>
      <path d="M41 48h155l-17 16H67z" fill="#963a33"/><path d="M41 48h155l-9 8H54z" fill="#323b3f"/>
      <path d="M56 30h24v18H56z" fill="#f0dfbc"/><path d="M56 34h24m-16-5v-8h5" stroke="#323b3f" stroke-width="2"/>
      <path d="M89 44h90m-79-4v9m18-9v9m18-9v9m18-9v9m18-9v9" stroke="#d4b28b" stroke-width="2"/>
      <path d="M97 46l5-10 4 7 6-4 3 7z" fill="#ffb66f"/>
    """),
    "mine": ("dust", """
      <path d="M0 49l42-34 15 11 30-20 25 22 31-14 48 26 30-12 19 17v31H0z" fill="#a66e56"/>
      <path d="M0 55l57-29 13 20 39-28 54 30 36-13 41 18v23H0z" fill="#7d6756"/>
      <path d="M0 62l60-11 63 5 54-5 63 11v14H0z" fill="#bd986d"/>
      <path d="M97 64l11-47h26l11 47m-43-23h38m-32-24l32 24-43 23m37-47l-32 24 43 23m-24-48v48" fill="none" stroke="#303737" stroke-width="3"/>
      <circle cx="121" cy="19" r="7" fill="#b99a77" stroke="#303737" stroke-width="3"/>
      <path d="M161 54h33l12 10h-53zm-129 1h38v11H32z" fill="#5c5047"/>
    """),
    "podium": ("hall", """
      <path d="M12 0h22v76H12zm43 0h12v76H55zm117 0h12v76h-12zm35 0h23v76h-23z" fill="#ca9d99" opacity=".26"/>
      <ellipse cx="119" cy="73" rx="94" ry="13" fill="#543943"/>
      <path d="M98 47q2-15 22-15t23 15z" fill="#292b3b"/><circle cx="120" cy="24" r="9" fill="#d0a187"/>
      <path d="M86 47h68l-8 29H94z" fill="#722f43"/><path d="M93 49h53" stroke="#e9c5a2" stroke-width="3"/>
      <path d="M108 46l-10-15h-10m43 15 10-15h11" stroke="#262735" stroke-width="2.3" fill="none"/>
      <path d="M114 58h13v9h-13z" fill="#e7c19d"/>
    """),
    "road": ("dust", """
      <path d="M0 38q22-17 56 0 48-17 102 2 49-17 82-2v38H0z" fill="#788372"/>
      <path d="M0 75l106-39h17l72 40z" fill="#c2a37a"/>
      <path d="M0 49l37-4 25 4m109-4 37-5 32 8" fill="none" stroke="#d2be9b" opacity=".5"/>
    """ + crowd([(120, 37, "#544f49", .55), (108, 39, "#624341", .65),
                   (100, 43, "#5f574c", .75), (84, 46, "#7e4542", .95),
                   (129, 45, "#42545b", .94), (63, 49, "#394c4a", 1.1),
                   (149, 51, "#713f3e", 1.05)]) + """
      <path d="M52 44h10v16H51zm93-10h12v8h-12z" fill="#d7c29a"/>
    """),
    "tents": ("rain", """
      <path d="M0 40h240v36H0z" fill="#567583"/>
      <path d="M18 49l25-24 24 24zm41 5 31-30 29 30zm73-2 30-23 29 23zm45 5 23-24 25 24z" fill="#ceae85"/>
      <path d="M43 25l8 24h16zm47-1 8 30h21zm72 5 8 23h21zm38 4 6 24h19z" fill="#8b6c59"/>
      <path d="M74 54l11-17 5 17zm70-2 12-13 5 13z" fill="#4b4e50"/>
      <use href="#ripples" stroke="#d1dbcd" opacity=".66"/>
      <path d="M24 11l-4 8m33-6-4 8m62-9-4 8m29-5-4 8m41-8-4 8m44-11-4 8m19-1-4 8" stroke="#e6e1d5" opacity=".74"/>
    """),
    "flags": ("cold", """
      <path d="M0 45h22V25h33v20h9V32h33v13h21V23h26v22h16V29h23v16h16V21h25v24h16v31H0z" fill="#776f6a"/>
      <path d="M31 31h13m-13 6h13m83-8h10m73 0h10m-10 8h10" stroke="#e2c8a4" opacity=".65"/>
      <path d="M47 56V13m62 43V16m65 45V12" stroke="#392e30" stroke-width="2"/>
      <path d="M48 13l31 5v16l-31-5zm62 3 29 4v15l-29-4zm65-4 33 4v17l-33-5z" fill="#a63d3e"/>
      <path d="M49 19l29 5v5l-29-5zm62 2 27 4v5l-27-4zm65-3 31 4v5l-31-4z" fill="#f3e6cd"/>
    """ + crowd([(x, y, c, s) for x, y, c, s in [
        (23, 48, "#3c4546", 1), (45, 52, "#38383e", 1), (68, 48, "#514445", 1.1),
        (89, 55, "#3c4546", 1), (109, 48, "#3f373e", 1.1), (133, 53, "#49393e", 1),
        (153, 45, "#364349", 1.2), (176, 54, "#41454b", 1), (193, 49, "#55444c", 1),
        (213, 53, "#3c4546", 1)] ])),
    "convoy": ("sea", """
      <path d="M0 43l37-23 23 18 32-13 42 19 52-27 54 28v31H0z" fill="#718478"/>
      <path d="M61 76l82-34h24l52 34z" fill="#a38b76"/>
      <path d="M115 68l45-23" stroke="#dec3a0" stroke-width="1.8" stroke-dasharray="6 5"/>
    """ + crowd([(30, 41, "#62453d", .85), (47, 44, "#424a45", .88),
                   (62, 38, "#8a5247", .96), (81, 45, "#454344", .87),
                   (188, 42, "#734e45", .9), (205, 41, "#42464a", .9),
                   (222, 45, "#805347", .9)]) + """
      <use href="#suv" transform="translate(140 42) scale(.58)"/>
      <use href="#suv" transform="translate(96 52) scale(1.03)"/>
    """),
    "crosses": ("dust", """
      <path d="M0 48V34h33V21h37v13h30v14h61V20h49v28h30v28H0z" fill="#a28670"/>
      <path d="M37 26h28m-23 6v14m10-14v14m10-14v14m106-13h34m-28 2v12m11-12v12m11-12v12" stroke="#dfc1a0" stroke-width="2"/>
      <path d="M62 60V13m89 48V18" stroke="#4d4545" stroke-width="2"/>
      <path d="M48 13h27v21H48zm89 5h27v21h-27z" fill="#faf0d8"/>
      <path d="M56 24h11m-5.5-6v12m83-1h11m-5.5-6v12" stroke="#a34142" stroke-width="3"/>
    """ + crowd([(22, 51, "#64534a", .95), (45, 49, "#4c5a58", 1.1),
                   (66, 48, "#665749", 1), (90, 47, "#506161", 1.1),
                   (113, 51, "#756462", 1), (137, 48, "#456267", 1.12),
                   (159, 54, "#71534d", 1), (181, 47, "#546368", 1),
                   (202, 50, "#65464d", 1), (222, 52, "#4f6261", 1)])),
    "race": ("sea", """
      <path d="M0 31h240v17H0z" fill="#b69c80"/>
      <path d="M23 30l20-14h50l23 14zM122 30l22-11h48l21 11z" fill="#6a7277"/>
      <path d="M0 46l240-10v40H0z" fill="#51565a"/>
      <path d="M0 66l240-16" stroke="#e0d5b8" stroke-width="5"/>
      <path d="M0 66l240-16" stroke="#ab4948" stroke-dasharray="13 10" stroke-width="5"/>
      <path d="M54 34h20v6H57zm9 7h8v11h-7zm4 11 20-4 16-8 12-14h15l6 11 14 4 29 1 8 6-24 5-19 6H67z" fill="#25384d"/>
      <path d="M74 52l45-11 20 1 40 1-25 5-32 4-34 4z" fill="#a53638"/>
      <path d="M112 37l8-8 9 1 4 5z" fill="#e4ad65"/>
      <circle cx="80" cy="55" r="9" fill="#272729"/><circle cx="160" cy="52" r="8" fill="#272729"/>
      <path d="M81 52l-2 6m82-9-2 6" stroke="#99968c" stroke-width="2"/>
    """),
}


def illustration(name, x, y, width, height):
    sky, artwork = SCENES[name]
    return (
        f'<svg x="{x}" y="{y}" width="{width}" height="{height}" '
        f'viewBox="0 0 240 76" preserveAspectRatio="none">'
        f'<rect width="240" height="76" fill="url(#sky-{sky})"/>{artwork}</svg>'
    )
