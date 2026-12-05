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
      <path d="M125 35l40-15 28 9 22-14 25 11v14H125z" fill="#889a9a"/>
      <path d="M0 36h240v39H0z" fill="#367489"/>
      <path d="M0 45h47m124 1h57M3 55h59m125 0h44M0 66h94m57 3h87" stroke="#72a7b4" stroke-width="2"/>
      <path d="M49 60l32-7 68 2 41-1-35 15H73z" fill="#aed1d6"/>
      <path d="M60 54l18-8 80-1 24 7-24 13H84z" fill="#263849"/>
      <path d="M60 54l18-8 80-1 24 7-28 5H84z" fill="#b5c3c7"/>
      <path d="M87 46l13-13h32l9 14-32 4z" fill="#81969f"/>
      <path d="M104 35h21l6 7h-32z" fill="#435d70"/>
      <path d="M111 35V23h13m4 12v-8" stroke="#263849" stroke-width="2.7" fill="none"/>
      <path d="M9 23h22" stroke="#476477" stroke-width="2" stroke-dasharray="4 3"/>
      <path d="M33 21l13-2-5-8h7l11 7 19 1 9 3-9 3-20 1-14 7-6-1 7-8H33z" fill="#25384c"/>
    """),
    "port": ("#e5c58d", """
      <path d="M0 46h240v29H0z" fill="#3c7282"/>
      <path d="M0 48h110l25 10h59v10h-65l-31-10H0z" fill="#384651"/>
      <path d="M58 50V19l49 3-25 15H58m45-13v13m-20 1v13M27 50V34h25v16"
            fill="none" stroke="#384651" stroke-width="4.5"/>
      <path d="M229 10l-78 31 12-2z" fill="#fff3ce"/>
      <path d="M167 34l-22 9 3-6 16-6z" fill="#9f3c3b"/>
      <path d="M136 57l-12-14 12 3 5-12 4 12 14 4-13 5-5 7z" fill="#eeac60"/>
      <path d="M163 71h45m-194-7h64" stroke="#77a3ab" stroke-width="2"/>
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
