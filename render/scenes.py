"""Flat vector scenes for the illustrated stories."""

DEFS = """
<g id="voter">
  <circle cy="-15" r="5"/>
  <path d="M-5-8h10l4 15H5v12H1L0 8l-2 11h-4l1-12h-4z"/>
</g>
<g id="drum">
  <path d="M-19 0h38v24c0 8-38 8-38 0z" fill="currentColor"/>
  <path d="M-19 18c3 5 35 5 38 0v6c0 8-38 8-38 0z" fill="#1c293a" opacity=".24"/>
  <ellipse rx="19" ry="6" fill="#f6dfb1"/>
  <ellipse rx="7" ry="2" fill="#243143"/>
</g>
<path id="drone" d="M-14-4h10v2h-4l3 3h10l3-3H4v-2h10v2h-3L7 3H4v3h-8V3h-3l-4-5h-3z"/>
<g id="suv">
  <path d="M0 10l10-4 9-9h28l11 8 12 3v13H0z" fill="currentColor"/>
  <path d="M20 0h25l8 7H13z" fill="#b9d3db"/>
  <path d="M33-1v9M2 13h7m51 0h8" fill="none" stroke="#f5e6bd" stroke-width="2.5"/>
  <circle cx="14" cy="21" r="6" fill="#152234"/><circle cx="55" cy="21" r="6" fill="#152234"/>
</g>
"""

SCENES = {
    "dam": ("#223453", """
      <path d="M0 42l44-9 23 9 53-9 40 10 54-7 26 4v35H0z" fill="#334f6c"/>
      <path d="M0 52h34V41h13v11h9V31h15v21h6V42h12v10h7V37h13v15h15v23H0z" fill="#15243a"/>
      <path d="M58 38h10m-10 6h10m30 1h8m-67 1h5" stroke="#f2c87b" stroke-width="2"/>
      <path d="M111 51l49-5 80-11v40H107z" fill="#3b7189"/>
      <path d="M164 48h23m9 0h27m-43 9h24m8 0h28m-31 10h22" stroke="#82abb9" stroke-width="2"/>
      <path d="M75 63l27-14 88 13-12 13H75z" fill="#a6b7bd"/>
      <path d="M75 63l27-10 82 13-6 9H75z" fill="#657e90"/>
      <path d="M119 56l-7 19m31-15-6 15m26-12-5 12" stroke="#334f6c" stroke-width="4"/>
      <path d="M102 49l88 13-6 4-82-13-27 10" fill="none" stroke="#d4ddd6" stroke-width="2.5"/>
      <path d="M42 5l53 16-12-1zM126 5l59 20-11-1z" fill="#f2c87b"/>
      <path d="M88 18l9 3m81 2l9 3" stroke="#f08c67" stroke-width="2.5" stroke-linecap="round"/>
      <g fill="#c5d9e4">
        <use href="#drone" x="34" y="26"/><use href="#drone" x="111" y="30"/>
        <use href="#drone" x="151" y="34"/>
      </g>
    """),
    "marbles": ("#edcf91", """
      <path d="M0 48l63-10 59 7 64-8 54 4v34H0z" fill="#c79e65"/>
      <path d="M0 27l54-14 68 13v6H0z" fill="#9a493e"/>
      <path d="M12 57V29m95 20V28" stroke="#85574a" stroke-width="4"/>
      <path d="M118 62h122v13H118z" fill="#b88b59"/>
      <use href="#voter" x="133" y="44" fill="#30434a"/>
      <use href="#voter" x="158" y="45" fill="#863e43"/>
      <use href="#voter" x="184" y="43" fill="#496253"/>
      <use href="#voter" x="209" y="46" fill="#6b4844"/>
      <use href="#voter" x="231" y="44" fill="#344755"/>
      <path d="M0 58h124l10 17H0z" fill="#825c49"/>
      <use href="#drum" x="23" y="46" color="#a83940"/>
      <use href="#drum" x="62" y="46" color="#2c6758"/>
      <use href="#drum" x="101" y="46" color="#346184"/>
      <path d="M38 24l20 6 9-2 3 3-7 4-9 1-23-7z" fill="#67403c"/>
      <path d="M62 33v4" stroke="#fff2d3" stroke-width="1.8" stroke-linecap="round"/>
      <circle cx="62" cy="40" r="3.3" fill="#fff8e4" stroke="#633e3c" stroke-width="1.2"/>
    """),
    "droneboat": ("#b9d3d9", """
      <path d="M107 37l58-17 28 9 22-14 25 11v15H107z" fill="#889a9a"/>
      <path d="M0 38h240v37H0z" fill="#367489"/>
      <path d="M0 55l78-8 162 2v26H0z" fill="#d5b58a"/>
      <path d="M1 44h63m120-3h57M0 52l78-5 161 2" stroke="#90b8bb" stroke-width="2" fill="none"/>
      <path d="M49 60l32-7 68 2 41-1-35 15H73z" fill="#a5876d"/>
      <path d="M60 54l18-8 80-1 24 7-24 13H84z" fill="#263849"/>
      <path d="M60 54l18-8 80-1 24 7-28 5H84z" fill="#b5c3c7"/>
      <path d="M87 46l13-13h32l9 14-32 4z" fill="#81969f"/>
      <path d="M104 35h21l6 7h-32z" fill="#435d70"/>
      <path d="M111 35V23h13m4 12v-8" stroke="#263849" stroke-width="2.7" fill="none"/>
    """),
    "intercept": ("#22324e", """
      <path d="M0 48h240v27H0z" fill="#316080"/>
      <path d="M0 55V43h12v12h6V37h10v18h7V45h9V25h10v30h7V41h14v14h10V37h8v18h12V46h16v9h15v20H0z" fill="#15233a"/>
      <path d="M44 27l5-10 5 10m-9 4h8m-8 7h8m-32 4h5m68 0h-6m19 10h10"
            fill="none" stroke="#e9bd76" stroke-width="2"/>
      <path d="M165 4l-78 17 17-8z" fill="#efad71"/>
      <path d="M43 36l37-16-8 7z" fill="#b5d6de"/>
      <path d="M83 7l3 10 10-3-8 8 6 8-10-4-7 7 2-10-8-5 10-1z" fill="#fff2c9"/>
      <path d="M138 63h23m17 7h42m-65 2h15" stroke="#6c9bb2" stroke-width="2"/>
      <path d="M240 51h-48l-13 8h-25v8h32l14-7h40z" fill="#192b40"/>
      <path d="M214 55V29l-34 4 17 9h17m-31-8v13m14-5v14M224 55V41h13v14"
            fill="none" stroke="#13263b" stroke-width="4"/>
      <path d="M157 59h6m21 0h6m13-4h5m22 0h5" stroke="#e9bd76" stroke-width="2"/>
    """),
    "gate": ("#b6c6c6", """
      <path d="M0 39l36-12 21 11 29-8 57 13 38-13 59 8v37H0z" fill="#8b998c"/>
      <path d="M0 58h240v17H0z" fill="#a58e77"/>
      <path d="M67 34h106v30H67z" fill="#dfceaa"/>
      <path d="M59 34l61-19 61 19z" fill="#344555"/>
      <path d="M84 37v27m17-27v27m19-27v27m19-27v27m17-27v27M63 64h116" stroke="#6a675f" stroke-width="5"/>
      <path d="M20 46v22m200-22v22M0 53h59m122 0h59M0 61h59m122 0h59" stroke="#344555" stroke-width="3"/>
    """),
    "blackout": ("#273752", """
      <path d="M0 45h240v30H0z" fill="#1b283f"/>
      <path d="M0 28h22v47H0zm33-10h37v57H33zm47 17h25v40H80zm37-13h34v53h-34zm89 12h34v41h-34z"
            fill="#141f34"/>
      <path d="M6 39h10m25-11h21m-21 10h21m-21 10h21m-21 10h21m67-25h15m-15 11h15m-15 11h15m76-8h14"
            stroke="#4d5665" stroke-width="3" stroke-dasharray="4 3"/>
      <path d="M155 75l17-58h8l17 58m-35-22h28m-25-12h22m-26-10h30m-26 10 25 12m-3-12-25 12M0 17q80 20 160 14m31 0 49-15"
            fill="none" stroke="#91a6b6" stroke-width="2.8"/>
    """),
    "bitcoin": ("#ddd6c2", """
      <path d="M0 19h240M0 37h240M0 55h240m-192-55v75m48-75v75m48-75v75m48-75v75"
            stroke="#c0b8a3" stroke-width="1.3"/>
      <path d="M18 15l32 11 20-7 28 19 23-1 30 16 29 9 37-7" fill="none" stroke="#982f39" stroke-width="5"/>
      <circle cx="161" cy="31" r="22" fill="#c27a36"/>
      <circle cx="161" cy="31" r="18" fill="#f0bc6c" stroke="#8f572f" stroke-width="1.5"/>
      <path d="M152 21h10q12 0 6 9 11 8-4 12h-12m4-21v21m2-26v5m5-5v5m-5 21v5m5-5v5m-7-17h6"
            fill="none" stroke="#583b36" stroke-width="3.2"/>
    """),
    "tunnel": ("#b4b4a7", """
      <path d="M0 57l31-19 73-17 46-3 67 26 23 16v15H0z" fill="#8b887b"/>
      <path d="M67 75V57a51 40 0 0 1 102 0v18z" fill="#c1ad90"/>
      <path d="M75 75V57a43 34 0 0 1 86 0v18z" fill="#263344"/>
      <path d="M85 75l27-17h12l27 17z" fill="#686671"/>
      <path d="M116 74l3-13" stroke="#efdbad" stroke-width="2"/>
      <path d="M118 58c-11-6-17-14-6-20-22-6-18-18-3-18-14-10-1-21 15-15 15-9 35-4 33 5 20 2 27 18 3 20 12 10 0 18-12 17 4 10-14 15-30 11z"
            fill="#565761" opacity=".88"/>
      <path d="M107 58h20" stroke="#dc925e" stroke-width="3"/>
    """),
    "visas": ("#a9becd", """
      <path d="M0 49h240v26H0z" fill="#8096a7"/>
      <path d="M145 51V28h71v23m-78-23 42-15 43 15z" fill="#536779"/>
      <path d="M154 48V30m13 18V30m13 18V30m13 18V30m13 18V30" stroke="#bdcbd0" stroke-width="4"/>
      <path d="M45 20l50-7 8 48-50 7z" fill="#854751" stroke="#592d3c" stroke-width="2"/>
      <path d="M85 27l47 4-4 35-47-4z" fill="#f1dfba" stroke="#5e6e78" stroke-width="2"/>
      <circle cx="108" cy="46" r="9" fill="none" stroke="#854751" stroke-width="2"/>
      <path d="M101 47l4 4 8-9m-57-7 20-3m-19 11 20-3" fill="none" stroke="#d5b582" stroke-width="2.5"/>
    """),
    "tanker": ("#bfd6d6", """
      <path d="M0 39h240v36H0z" fill="#326e83"/>
      <path d="M90 42c-16-7-16-16 0-18-4-10 8-16 19-12 8-12 30-9 35 2 20-1 24 14 6 20l-20 8z" fill="#546470"/>
      <path d="M21 47h195l-22 19H51z" fill="#a6423e"/>
      <path d="M21 47h195l-10 8H35z" fill="#243448"/>
      <path d="M40 29h35v18H40z" fill="#fff0d0"/>
      <path d="M42 34h30m-17-5v-9h8m28 22h93" stroke="#394b58" stroke-width="3.5" fill="none"/>
      <path d="M86 62h-46m142 8h52m-204 0h56" stroke="#8cb7bc" stroke-width="2"/>
    """),
    "mine": ("#edc184", """
      <path d="M0 50l42-27 28 16 35-27 39 26 35-25 61 41v21H0z" fill="#a76852"/>
      <path d="M0 64l58-17 65 11 52-13 65 14v16H0z" fill="#c99160"/>
      <path d="M82 71l22-54h27l26 54m-67-14h60m-52-18h43m-38-22 39 22-51 19m40-41-33 22 51 19"
            fill="none" stroke="#263c45" stroke-width="4"/>
      <circle cx="118" cy="17" r="9" fill="#e1b876" stroke="#263c45" stroke-width="4"/>
      <path d="M26 57h38v14H26zm146 4 15-9h25l13 9v10h-53z" fill="#674f47"/>
    """),
    "podium": ("#485473", """
      <path d="M32 0h37v75H32zm140 0h36v75h-36z" fill="#697896"/>
      <path d="M0 65h240v10H0z" fill="#29344f"/>
      <path d="M86 47c3-11 13-17 34-17s32 6 35 17z" fill="#19293d"/>
      <circle cx="120" cy="20" r="12" fill="#e0ad8b"/>
      <path d="M111 36l9 8 9-8" fill="#f3e0c7"/>
      <path d="M79 45h82l-9 30H88z" fill="#813a4b"/>
      <path d="M79 46h82" stroke="#e7bc90" stroke-width="3"/>
      <path d="M102 45l-10-13H78m60 13 10-13h14" stroke="#19293d" stroke-width="3" fill="none"/>
      <path d="M112 56h16v10h-16z" fill="#d6a876"/>
    """),
    "road": ("#e9c78e", """
      <path d="M0 39q21-17 51-4 40-24 93 3 52-22 96 4v33H0z" fill="#758671"/>
      <path d="M0 56l75-11 85 3 80 10v17H0z" fill="#536f65"/>
      <path d="M35 75l75-35h15l87 35z" fill="#d7ae7e"/>
      <use href="#voter" transform="translate(114 46) scale(.68)" fill="#36494b"/>
      <use href="#voter" transform="translate(98 53) scale(.95)" fill="#86463f"/>
      <use href="#voter" transform="translate(135 57) scale(1.04)" fill="#344b61"/>
      <use href="#voter" transform="translate(71 53) scale(1.15)" fill="#303d48"/>
      <path d="M63 44h9v15H61zM134 46h8v9h-8z" fill="#edce98"/>
    """),
    "tents": ("#8eaebc", """
      <path d="M0 42h240v33H0z" fill="#3d6f88"/>
      <path d="M13 54l37-29 34 29zm53 4 44-37 43 37zm75-4 41-32 40 32z" fill="#e4c89f"/>
      <path d="M50 25l15 29h19zm60-4 18 37h25zm72 1 15 32h25z" fill="#a47f68"/>
      <path d="M97 58l11-21 9 21zm72-4 12-18 8 18z" fill="#665764"/>
      <path d="M0 60h240v15H0z" fill="#4d8297"/>
      <path d="M9 65h34m16 0h80m28 0h55m-181 5h61m46 0h43" stroke="#a9c5c8" stroke-width="2"/>
      <path d="M35 8l-9 14m60-13-9 14m65-14-8 14m67-16-8 14m34-4-8 14"
            stroke="#e4eef0" stroke-width="2.7"/>
    """),
    "flags": ("#dcbea7", """
      <path d="M0 49h17V31h27v18h80V32h32v17h52V25h22v24h10v26H0z" fill="#aa8d82"/>
      <path d="M64 63V11m59 48V7m51 57V15" stroke="#283a4b" stroke-width="3"/>
      <path d="M64 11l40 5v22l-40-5zm59-4 44 4v22l-44-4zm51 8 41 5v21l-41-5z" fill="#a23b3f"/>
      <path d="M65 18l38 5v8l-38-5zm59-4 42 4v8l-42-4zm51 8 39 5v7l-39-5z" fill="#f6e9d1"/>
      <path d="M81 26l4-4 4 5zm60-3 4-5 4 6zm48 7 4-5 4 5z" fill="#386352"/>
      <use href="#voter" x="35" y="59" fill="#344958"/><use href="#voter" x="66" y="57" fill="#293c50"/>
      <use href="#voter" x="95" y="61" fill="#68454b"/><use href="#voter" x="128" y="55" fill="#324957"/>
      <use href="#voter" x="159" y="60" fill="#38475a"/><use href="#voter" x="185" y="57" fill="#6c4651"/>
      <use href="#voter" x="210" y="61" fill="#314759"/>
    """),
    "convoy": ("#c0d2cb", """
      <path d="M0 47l34-18 35 8 36-12 32 18 43-19 60 24v27H0z" fill="#739181"/>
      <path d="M30 75l103-40h18l76 40z" fill="#b09b86"/>
      <use href="#voter" x="48" y="52" fill="#374e52"/><use href="#voter" x="69" y="56" fill="#8c4942"/>
      <use href="#voter" x="196" y="51" fill="#344c57"/><use href="#voter" x="218" y="55" fill="#784c48"/>
      <use href="#suv" transform="translate(115 37) scale(.75)" color="#5a6973"/>
      <use href="#suv" transform="translate(87 49) scale(1.17)" color="#243848"/>
    """),
    "crosses": ("#e5c79e", """
      <path d="M0 48V30h27V21h43v27h84V26h48v22h38v27H0z" fill="#bd987b"/>
      <path d="M33 27h30m-22 5v12m13-12v12m108-12h31m-25 3v11m16-11v11" stroke="#f3d7a8" stroke-width="2.5"/>
      <path d="M72 65V12m87 52V17" stroke="#57484c" stroke-width="3"/>
      <path d="M48 10h48v29H48zm87 6h48v28h-48z" fill="#fff6e5"/>
      <path d="M62 25h20m-10-9v18m77-4h20m-10-9v18" stroke="#a33e43" stroke-width="4"/>
      <use href="#voter" x="33" y="59" fill="#3a5362"/><use href="#voter" x="62" y="59" fill="#654955"/>
      <use href="#voter" x="94" y="58" fill="#496e70"/><use href="#voter" x="122" y="61" fill="#3b4d62"/>
      <use href="#voter" x="154" y="59" fill="#755351"/><use href="#voter" x="185" y="61" fill="#446369"/>
      <use href="#voter" x="212" y="56" fill="#334b60"/>
    """),
    "race": ("#b9d1d9", """
      <path d="M17 37l25-15h57l20 15zm105 0 23-18h56l27 18z" fill="#7b909c"/>
      <path d="M0 47l240-11v39H0z" fill="#4c5967"/>
      <path d="M0 74l240-18" stroke="#f1e4c7" stroke-width="8"/>
      <path d="M0 74l240-18" stroke="#b44143" stroke-width="8" stroke-dasharray="16 13"/>
      <path d="M44 38h27v9H48zm12 8h12v10H54zm10 9 32-6 20-12 10-14h15l9 14 16 6 40 1 9 8-26 5-14 6H61z"
            fill="#172a43"/>
      <path d="M70 55l55-16 31 2 50 3-24 6-45 5-69 5z" fill="#a63a40"/>
      <path d="M120 35l10-10h10l6 9z" fill="#edb36e"/>
      <circle cx="85" cy="58" r="12" fill="#1c2330"/><circle cx="177" cy="55" r="11" fill="#1c2330"/>
      <circle cx="85" cy="58" r="4" fill="#7d8c99"/><circle cx="177" cy="55" r="4" fill="#7d8c99"/>
    """),
}


def illustration(name, x, y, width, height):
    sky, artwork = SCENES[name]
    return (
        f'<svg x="{x}" y="{y}" width="{width}" height="{height}" '
        f'viewBox="0 0 240 75" preserveAspectRatio="none">'
        f'<rect width="240" height="75" fill="{sky}"/>{artwork}</svg>'
    )
