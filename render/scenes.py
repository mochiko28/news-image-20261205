"""Paint the eleven editorial illustrations in their final pixel coordinates."""

# The sky colors run from the top of the frame to the horizon. The silhouettes
# are drawn twice so the warm rim follows each foreground contour.
SCENES = {
    "dam": (
        ("#253764", "#517da2", "#d4a890"), (210, 49), "#98bbd0", "#202b44",
        "M-8 128Q29 118 61 122L112 140 188 147 231 148 269 142 337 129V160H-8Z",
        """
        <path d="M0 47 39 54 89 50 149 61 205 55 274 62 328 48V74H0Z" fill="#7797aa"/>
        <path d="M0 79 27 67 45 72 72 62 101 71 133 58 167 67 205 63 252 69 288 58 328 62V117H0Z" fill="#455e79"/>
        <path d="M0 94V77h17V66h15v15h24V66l7-12 7 12v13h11V65l8-16 8 16v14h11V70h14v17h24v16H0Z" fill="#303954"/>
        <path d="M0 95Q101 80 185 84q74-19 143-11v77H0Z" fill="#4f7b98"/>
        <path d="m2 106 73-8 54 7-66 4 21 7-84 9zm189-24 75-7 30 4-87 14z" fill="#8eabb9"/>
        <path d="M74 117 172 59 330 72v58l-166-18-60 38H52Z" fill="#33516c"/>
        <path d="M74 117 172 59 330 72v11L172 74l-91 50Z" fill="#d6c3a6"/>
        <path d="m172 74 158 9v12L173 83l-67 31-25 10z" fill="#7e8d9d"/>
        <path d="m165 87-14 28m42-30-14 31m45-29-13 34m45-32-13 35m47-32-11 36m44-32-9 35"
              stroke="#bac6c4" fill="none" stroke-width="8"/>
        <path d="m149 114-23 16m52-13-17 18m49-14-16 15m48-12-13 13m47-10-13 12"
              stroke="#e4e2cf" stroke-width="8" stroke-linecap="round"/>
        <path d="M58 14Q125 18 173 46 110 25 63 22zm95-7q54 3 98 30-55-17-97-24z" fill="#e4ad88"/>
        <path d="m165 38 23 12-9 3-20-11zm80-8 24 11-9 5-20-12z" fill="#ffe3aa"/>
        """,
    ),
    "marbles": (
        ("#925540", "#d48d5d", "#efbe7a"), (163, 48), "#edc17b", "#352e39",
        "M-8 142Q23 130 42 135l35-8 39 14 63 3 57-8 45 4 56-7v28H-8Z",
        """
        <path d="M0 61q46-30 92-13 56 8 104-8 68-19 132 10v55H0Z" fill="#ac735a"/>
        <path d="M0 34 52 14l59 24H0Zm19 4h10v57H19zm66 0h8v56h-8z" fill="#805550"/>
        <path d="M0 96Q115 74 177 90t151-12v72H0Z" fill="#bc8c63"/>
        <path d="M267 68q-11-12 0-22 14-7 21 5l-3 18q17 6 21 29h-57q1-21 18-30zm46 3q-8-12 3-21 6-3 12 0v51h-25q4-22 10-30Z" fill="#6d655f"/>
        <path d="M30 95h77v34q-39 21-77 0zm179-15h69v47q-34 14-69 0z" fill="#8a534f"/>
        <ellipse cx="69" cy="96" rx="38" ry="11" fill="#d0a17b"/><ellipse cx="244" cy="80" rx="34" ry="9" fill="#d8ac80"/>
        <path d="M91 94h125v43q-66 28-125-1Z" fill="#2d6869"/>
        <path d="M99 110q52 22 113-1v16q-64 24-113 1Z" fill="#529689"/>
        <path d="M113 108v34m77-33v34" stroke="#8eb3a0" stroke-width="6"/>
        <ellipse cx="153" cy="95" rx="63" ry="20" fill="#9cb6a1"/>
        <path d="M101 95q12-16 49-17 35 0 58 12-50-14-107 5Z" fill="#f4e1b2"/>
        <ellipse cx="152" cy="96" rx="24" ry="9" fill="#273740"/>
        <path d="M185-8 238-8l-14 34-22 17-23 9-13 15q-8 9-16 3-5-4 0-11l11-15-29 9q-11 4-14-3-3-9 9-14l30-13Z" fill="#825045"/>
        <path d="m183 12 26 15-27 14-23 8-26 10-9-4 36-19Z" fill="#c38561"/>
        <path d="M190-8h58l-16 40-51-16Z" fill="#316f71"/>
        <path d="m185 1 52 17-5 9-50-18Z" fill="#6caa98"/>
        <circle cx="155" cy="77" r="12" fill="#b77846"/>
        <circle cx="152" cy="74" r="10" fill="#ffdfa1"/>
        <path d="M144 74q2-7 11-6" fill="none" stroke="#fff0c7" stroke-width="4" stroke-linecap="round"/>
        """,
    ),
    "intercept": (
        ("#3c385a", "#7a657e", "#c68b80"), (182, 51), "#c6927b", "#30283e",
        "M-8 131q48-9 82-5l47 14 31 2 22-10 59 2 102-38v65H-8Z",
        """
        <path d="M0 21q42 19 95 19l50 15-75 1L0 50zm216 38 36-8 76 1v29l-82-3z" fill="#8d728b"/>
        <path d="M0 100V83h18V73h18v14h14V76h19v19h25V84h17v10h37V82h19v16h45V86h20v18h96v46H0Z" fill="#625471"/>
        <path d="M0 112V97h27v9h22V91l10-17 9 17v12h17l7-34 2-37 14 18h16l15-20 2 39 7 35h18V91h18v16h26v27H0Z" fill="#38374f"/>
        <path d="M96 67q23 11 44-2m-38 19h33m-39 16h47m-102 5h17m107-2h20"
              stroke="#e6ab7c" stroke-width="4" fill="none"/>
        <path d="M0 125q69-13 127-12 70-19 201-24v61H0Z" fill="#716781"/>
        <path d="m25 131 66-8 26 1-67 13zm151-15 44-10 48 1-74 14z" fill="#ae898b"/>
        <path d="m196 150 38-32 36-8 58-28v23l-47 24-41 7-5 14z" fill="#484158"/>
        <path d="m203 146 32-27 35-8 58-30v8l-54 29-37 10z" fill="#c59c99"/>
        <path d="M316 14Q256 16 184 55q52-23 132-29Z" fill="#ed9b6c"/>
        <path d="M87 101q40-29 94-47-35 18-73 49z" fill="#a9bac4"/>
        <ellipse cx="183" cy="55" rx="58" ry="45" fill="url(#scene-glow)"/>
        <path d="m180 16 9 29 28-12-18 19 32 10-35 4 9 24-21-19-22 14 10-23-30-8 32-5z" fill="#ecad7c"/>
        <path d="m183 35 6 15 18-9-11 13 18 7-19 2 5 13-15-11-12 10 5-16-18-4 18-2z" fill="#ffefb3"/>
        """,
    ),
    "gate": (
        ("#526e6c", "#a1a170", "#ddd092"), (144, 30), "#c3bb8b", "#242f3a",
        "M-8 71 46 64 87 83l46 4 46-11 34-6 39 2v24H-8Z",
        """
        <path d="M0 48Q30 21 68 34q37-17 63-8 34-5 54 7l59-8v63H0Z" fill="#7c8762"/>
        <path d="M0 58q63-12 117-10 55-3 127 4v36H0Z" fill="#949069"/>
        <path d="m0 71 103-23h39l87 40H16Z" fill="#afa483"/>
        <path d="M43 65V38h17v27m22 10V29h18v46m60 2V29h18v48m18-11V38h14v28" fill="#424e5a"/>
        <path d="m72 29 24-17h63l24 17-9 11H81Z" fill="#39464e"/>
        <path d="m72 29 24-17h63l-5 7H97L84 29Z" fill="#d4bb89"/>
        <path d="M87 40h7v31h-7zm77 0h6v29h-6z" fill="#b5aa82"/>
        <path d="m101 58 61 10" stroke="#efddba" stroke-width="7"/><path d="m103 58 57 10" stroke="#a45147" stroke-width="6" stroke-dasharray="10 9"/>
        <path d="M188 12v44" stroke="#474852" stroke-width="4"/>
        <path d="M189 14q17-8 38-5v22q-21-5-38 6Z" fill="#decda8"/>
        <path d="M189 16q17-8 38-5m-38 13q17-8 38-5m-38 13q17-8 38-5" fill="none" stroke="#a45147" stroke-width="4"/>
        <path d="M189 13q8-3 14-3v14l-14 5z" fill="#465977"/>
        """,
    ),
    "tunnel": (
        ("#593b48", "#b45d47", "#e59259"), (119, 50), "#dd966a", "#362c3a",
        "M-8 76Q34 64 61 68l40 12 53 8 29-7 67-1v16H-8Z",
        """
        <path d="M0 56 23 27 54 29 82 16 120 9l39 16 23 18 39-7 23 11v41H0Z" fill="#885858"/>
        <path d="m0 63 49-28 45 9 37-16 50 22 63 1v37H0Z" fill="#6c5355"/>
        <path d="M58 75V53c0-51 113-57 116 0v22Z" fill="#b18677"/>
        <path d="M69 74V54c1-39 89-44 94 0v20Z" fill="#452d3c"/>
        <path d="M75 68V55c5-30 71-38 82 0" fill="none" stroke="#704754" stroke-width="5"/>
        <path d="m75 69 85 1 34 18H40Z" fill="#825b61"/>
        <ellipse cx="116" cy="59" rx="58" ry="32" fill="url(#scene-glow)"/>
        <path d="M84 54q-14-18 1-24-17-14-9-27 13 12 26 10 22-11 34 3 18 7 8 24l12 16Z" fill="#684958"/>
        <path d="M105 54q-16-16-5-25 2 12 12 10l10-19q19 21 14 42zm-29 9q-10-7-3-19l11 15Z" fill="#e59350"/>
        <path d="M104 61q-7-8-3-16l10 8 7-15 8 24Z" fill="#ffd382"/>
        <path d="M99 54h44v19H99zm44 6h14l10 8v5h-24Z" fill="#d69b75"/>
        <path d="M100 57h39v4h-39zm48 5h8l5 5h-13Z" fill="#f3c397"/>
        <path d="M98 73h71m-62 3h9m33 0h8" stroke="#42313e" stroke-width="7" stroke-linecap="round"/>
        """,
    ),
    "water_cannon": (
        ("#397984", "#7bb7b2", "#d6c69f"), (143, 38), "#aad2c1", "#1c4a56",
        "M-8 80 25 74 59 78l29 1 23-8 22 9 37 4 47-10 38 3v21H-8Z",
        """
        <path d="M0 30q39-9 74-5l49-8 24 7q-31 10-91 9l-56 7zm153 5 39-9 52 1v6l-38 8Z" fill="#a5c7b6"/>
        <path d="M0 47q60-6 118-3 55-5 126-3v47H0Z" fill="#4a9297"/>
        <path d="m0 63 46-9 37 5-24 6-59 7zm142 7 70-11 32 2v8l-51 3-30 8Z" fill="#76b2a9"/>
        <path d="M-8 50h84L56 64H5z" fill="#315d6c"/>
        <path d="M3 43h48v9H3zm12-8h27v8H15Z" fill="#d0c3a0"/>
        <path d="M72 57 240 51l-31 22-106 2Z" fill="#244957"/>
        <path d="M72 57 240 51l-10 9-143 7Z" fill="#e5d7ae"/>
        <path d="m116 56 15-21 15-2 9-12 34 1 28 15 8 15z" fill="#d4d8bf"/>
        <path d="M151 28h38l18 12-64 2Z" fill="#4b7082"/>
        <path d="M171 23V9" stroke="#2f5969" stroke-width="4"/>
        <path d="m174 11 22 2v13l-22-2z" fill="#ac504e"/><path d="m174 11 22 2v6l-22-1z" fill="#436e8b"/>
        <path d="m174 11 11 7-11 6z" fill="#f6e3b7"/>
        <path d="m215 52-11 12-9 1 11-12z" fill="#ad5b4f"/>
        <path d="M44 42q40-33 91 2" fill="none" stroke="#dde5c9" stroke-width="8" stroke-linecap="round"/>
        <path d="m126 45-7-13 13 6 4-13 6 15 14-3-8 12 13 3-19 7Z" fill="#fff0ce"/>
        """,
    ),
    "bitcoin": (
        ("#59426f", "#8b6290", "#b37b91"), (104, 41), "#ba96a9", "#382c4d",
        "M-8 78Q30 73 61 77l77-6 38 9 27-5 47-2v24H-8Z",
        """
        <path d="M0 19h244v46H0Z" fill="#83688d"/>
        <path d="M0 39h244M0 61h244M43 0v88m42-88v88m42-88v88m42-88v88m42-88v88" fill="none" stroke="#b28fa9" stroke-width="3" opacity=".6"/>
        <path d="M30 21 82 31 126 28 163 49 177 43 227 69v19H30Z" fill="#64456f"/>
        <path d="M31 20 82 29 125 26 163 47 176 42 221 66m-22-2 26 4-11-20" stroke="#e39179" stroke-width="8" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
        <ellipse cx="105" cy="47" rx="32" ry="35" fill="#875342"/>
        <ellipse cx="99" cy="43" rx="32" ry="35" fill="#e9ad59"/>
        <path d="M69 45a30 33 0 0 1 42-32" fill="none" stroke="#ffe6a2" stroke-width="7"/>
        <ellipse cx="99" cy="44" rx="24" ry="27" fill="#f5c86c" stroke="#bb7a4e" stroke-width="3"/>
        <path d="M86 30h16q14 0 13 8-1 6-12 6h-12m12 0q16 0 13 9-2 8-13 8H87m5-31v31m5-37v6m7-6v6m-7 31v6m7-6v6" stroke="#6e4741" stroke-width="5" fill="none" stroke-linecap="round"/>
        """,
    ),
    "mine": (
        ("#9b6456", "#cf8e60", "#edbd7d"), (159, 34), "#c8a080", "#4f3944",
        "M-8 78 28 72 56 77 90 74l42 6 36-4 28 4 54-5v22H-8Z",
        """
        <path d="M0 52 42 23l23 15L107 8l46 33 26-9 27 15 38-9v50H0Z" fill="#a97362"/>
        <path d="M0 59 57 46l23 2 29-18 49 24 50-7 36 9v32H0Z" fill="#bc8d65"/>
        <path d="m0 62 48-7 59 4 53 1 84-8v10l-89 12-30-9L0 75Z" fill="#e1ac74"/>
        <path d="M59 75V60l23-10 28 11v14zm123 0V58l21-7 20 8v16Z" fill="#795763"/>
        <path d="M59 60l23-10 28 11-29-3zm123-2 21-7 20 8-21-1Z" fill="#e2b48b"/>
        <path d="m110 76 24-61h28l24 61m-67-21h57m-50-21h42m-34-19 34 19-49 21 64 20m-22-59-33 18 48 21-68 20" fill="none" stroke="#4f4a54" stroke-width="6" stroke-linejoin="round"/>
        <path d="m111 72 23-57h30m-38 19h42m-49 21h57" fill="none" stroke="#e1bb92" stroke-width="3"/>
        <circle cx="148" cy="15" r="10" fill="#5f4c51"/><circle cx="146" cy="13" r="6" fill="#d0a37a"/>
        """,
    ),
    "guayaquil": (
        ("#3b5477", "#708eaa", "#b6b5a7"), (112, 35), "#b0b5b6", "#2e455e",
        "M-8 81 30 76 55 82l35-3 33 6 49-8 41 4 39-4v20H-8Z",
        """
        <path d="M0 41V23h24v10h19V18h20v20h21V28h32v13h43V23h27v17h20V27h38v61H0Z" fill="#637e95"/>
        <path d="M0 54q63-12 121-4 63-5 123-1v39H0Z" fill="#5d879c"/>
        <path d="M27 60V39l25-15 31 14v24z" fill="#c09c82"/>
        <path d="m20 39 30-21 38 20-12 6-25-14-24 16z" fill="#845c68"/>
        <path d="M87 65V34l37-23 41 21v32z" fill="#eac499"/>
        <path d="m124 14 41 18v32h-35Z" fill="#ac8e89"/>
        <path d="m79 35 44-28 51 26-12 6-38-22-37 26Z" fill="#704d66"/>
        <path d="M99 37h12v21H99zm38-1h15v18h-15zm-22 10h12v18h-12z" fill="#53627b"/>
        <path d="M0 58q44-10 76-2l31 5 78-11 59 4v34H0Z" fill="#6b9aac"/>
        <path d="m0 71 91-8-18 9-73 4zm99 0 37-5 51 2-53 13-37-2zm77-11 46-7 22 5-14 5z" fill="#a8bcc1"/>
        <path d="m19 18-8 14m42-12-9 17m49-24-8 15m76-16-8 14m57-9-9 17m35-11-8 15" stroke="#bfced0" stroke-width="3" opacity=".7"/>
        """,
    ),
    "tents": (
        ("#735463", "#ab8184", "#d8aa91"), (103, 40), "#cba295", "#483c56",
        "M-8 76q35 1 59-3l40 8 35-3 40 5 37-8 49 1v23H-8Z",
        """
        <path d="M0 40 35 30 72 40 158 32l38 4 48-5v57H0Z" fill="#9d7f84"/>
        <path d="M0 49q45-9 104-2 71-7 140-6v47H0Z" fill="#867b95"/>
        <path d="m0 52 24-19 32 17-16 10zm166-4 22-20 24 16-4 10zm45 12 18-18 15 10v10z" fill="#c09a8e"/>
        <path d="m54 61 48-49 43 8 39 41-56 8Z" fill="#dcb998"/>
        <path d="m102 12 43 8 39 41-56 8Z" fill="#a18381"/>
        <path d="m54 61 48-49 26 57" fill="none" stroke="#f5d7ad" stroke-width="5"/>
        <path d="m84 65 18-35 15 37zm57-35 25 21-9 3-23-22z" fill="#665970"/>
        <path d="M0 66q52-12 96-5l36 4q58-11 112-6v29H0Z" fill="#887b97"/>
        <path d="m5 73 61-8 33 3-20 5-68 6zm94 5 48-11 47 1-51 11zm88-17 57-6v6l-38 6Z" fill="#c0a6ae"/>
        <path d="m39 10-7 14m32-4-7 14m79-27-8 16m45-12-8 16m56-9-10 18" stroke="#dbc1b5" stroke-width="3" opacity=".7"/>
        """,
    ),
    "road": (
        ("#4d7166", "#83a57a", "#ded29a"), (164, 27), "#b6bd8e", "#273d42",
        "M-8 80 39 77l43 5 47-8 35 5 56-11 30 4v25H-8Z",
        """
        <path d="M0 44q22-29 56-20 44-19 79 10 24 4 58-16 28-12 51 8v62H0Z" fill="#6a8769"/>
        <path d="M0 61 60 48l49 1 65-17 70 10v46H0Z" fill="#638f84"/>
        <path d="m0 70 155-34 89-4v9L67 88H0Z" fill="#535c5c"/>
        <path d="m0 67 154-33 90-4v6L52 84H0Z" fill="#b1a17e"/>
        <path d="M0 63 150 32l94-4M41 55V45m38 2V37m39 2V29m35 3V22m34 5v-8" fill="none" stroke="#516e63" stroke-width="3"/>
        <path d="M142 35q-6-8-1-15 10-8 16 3l-2 10 10 9-2 17 9 9-7 4-13-11-7 10-8-4 7-18-8 10-6-6 7-11Z" fill="#475a59"/>
        <path d="m162 36-14-2-5 11 16 7 7-7Z" fill="#c3a675"/>
        <path d="M96 30q-9-14 1-23 13-6 19 6l-3 14 12 11 2 19 13 17-9 5-15-16-7 14-13 2 7-24-12 10-8-8 10-17Z" fill="#33484d"/>
        <path d="m94 35-17-2-7 22 17 7 12-10Z" fill="#c38a5d"/>
        <path d="M78 37l14 4m-19 9 15 7" fill="none" stroke="#efd39a" stroke-width="4"/>
        <path d="m103 10 8 5m-7 24 9-3m5 9 8 7" stroke="#b8c29a" stroke-width="4" stroke-linecap="round"/>
        """,
    ),
}


def illustration(name, x, y, w, h, seed):
    sky, glow, rim, shadow, foreground, artwork = SCENES[name]
    # Local IDs are unique even when all scenes share one SVG document.
    prefix = f"scene-{name}"
    artwork = artwork.replace("#scene-glow", f"#{prefix}-glow")
    gx, gy = glow
    levels = "0 .11 .22 .33 .44 .56 .67 .78 .89 1"
    return f'''<svg id="{prefix}" x="{x}" y="{y}" width="{w}" height="{h}" overflow="hidden">
  <defs>
    <clipPath id="{prefix}-clip"><rect x="0" y="0" width="{w}" height="{h}"/></clipPath>
    <linearGradient id="{prefix}-sky" x2=".18" y2="1">
      <stop stop-color="{sky[0]}"/><stop offset=".56" stop-color="{sky[1]}"/><stop offset="1" stop-color="{sky[2]}"/>
    </linearGradient>
    <radialGradient id="{prefix}-glow">
      <stop stop-color="#fff0cd" stop-opacity=".62"/><stop offset="1" stop-color="#fff0cd" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="{prefix}-vignette" r=".69">
      <stop offset=".36" stop-color="#160f24" stop-opacity="0"/><stop offset="1" stop-color="#160f24" stop-opacity=".44"/>
    </radialGradient>
    <filter id="{prefix}-paint" filterUnits="userSpaceOnUse" x="-6" y="-6" width="{w + 12}" height="{h + 12}"
            color-interpolation-filters="sRGB">
      <feTurbulence type="fractalNoise" baseFrequency=".034" numOctaves="3" seed="{seed}" result="noise"/>
      <feDisplacementMap in="SourceGraphic" in2="noise" scale="6" xChannelSelector="R" yChannelSelector="G" result="warp"/>
      <feGaussianBlur in="warp" stdDeviation=".65" result="brush"/>
      <feDiffuseLighting in="noise" surfaceScale="1.55" diffuseConstant="1.06" lighting-color="#fff" result="relief">
        <feDistantLight azimuth="225" elevation="58"/>
      </feDiffuseLighting>
      <feComposite in="brush" in2="relief" operator="arithmetic" k1=".78" k2=".36" result="lit"/>
      <feComponentTransfer in="lit">
        <feFuncR type="discrete" tableValues="{levels}"/><feFuncG type="discrete" tableValues="{levels}"/>
        <feFuncB type="discrete" tableValues="{levels}"/>
      </feComponentTransfer>
    </filter>
  </defs>
  <g clip-path="url(#{prefix}-clip)">
    <g filter="url(#{prefix}-paint)">
      <rect x="-6" y="-6" width="{w + 12}" height="{h + 12}" fill="url(#{prefix}-sky)"/>
      <ellipse cx="{gx}" cy="{gy}" rx="{w * .43}" ry="{h * .66}" fill="url(#{prefix}-glow)" opacity=".65"/>
      {artwork}
      <path d="{foreground}" fill="{rim}" transform="translate(-2 -2)"/>
      <path d="{foreground}" fill="{shadow}"/>
    </g>
    <rect width="{w}" height="{h}" fill="url(#{prefix}-vignette)"/>
  </g>
</svg>'''
