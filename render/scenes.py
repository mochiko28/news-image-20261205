"""Paint the eleven editorial illustrations in their final pixel coordinates."""

# The sky colors run from the top of the frame to the horizon. The foreground
# path gets a warm rim. Some scenes also place crisp subjects over the paint.
SCENES = {
    "dam": (
        ("#1b2c4d", "#55758d", "#9e9da3"), (181, 52), "#435b74", "#202d49",
        "M-8 115Q64 105 109 112L211 122 337 111V132H-8Z",
        """
        <path d="M0 50Q57 42 117 49T219 48Q274 38 328 51V75H0Z" fill="#718396"/>
        <path d="M0 66Q70 61 128 65q62 3 133-5l67 3v62H0Z" fill="#416c88"/>
        <path d="M0 77h56m-44 8h70m137-17h90m-53 10h60M3 109h118m52-5h43" fill="none"
              stroke="#8da9b8" stroke-width="3"/>
        """,
        """
        <path d="M0 67V52h21v-9h21v15h13V34h23v5h7v23h12V44h19V33h9l5-15 5 15h6v17h13V37h19v24h11V46h21V35h31v25h13V49h20v12h13V48h22v16h24v6H0Z"
              fill="#111e2c"/>
        <path d="M56 37h19v25H56zm150 1h27v23h-27z" fill="#283e52"/>
        <path d="M61 43h10m-10 7h10m31-1h9m49-6h8m-8 7h8m43-7h17m-17 7h17m-17 7h17m27-3h8"
              fill="none" stroke="#d4b77f" stroke-width="2" stroke-dasharray="3 3"/>
        <path d="M8 80 131 65l201 7v8l-201-5L8 90Z" fill="#d4c5aa"/>
        <path d="M8 90 131 75l201 5v20l-201-5L8 111Z" fill="#8498a2"/>
        <path d="m20 90 18-2-3 20-19 3zm31-4 18-2-3 20-19 2zm31-4 18-2-3 20-19 2zm31-4 18-2-3 20-19 2zm32-2h18l-4 19h-18z"
              fill="#273d51"/>
        <path d="m38 87 6-1-4 22-6 1zm31-4 6-1-4 22-6 1zm31-4 6-1-4 22-6 1zm31-4 6 1-4 21-6 1zm32 1h6l-4 20h-6z"
              fill="#c5d0cf"/>
        <path d="m20 99 11-2-2 14-17 5zm31-4 11-1-2 13-17 5zm31-4 11-1-2 13-17 5zm31-4 11-1-2 13-17 5zm31-2h11l-3 12-15 3z"
              fill="#a6d0db"/>
        <path d="M165 0q51 2 91 26-49-17-91-26ZM231 0q44 1 76 15-35-7-76-15ZM133 6q41 3 71 22-41-12-71-22Z"
              fill="#d69a71"/>
        <path d="m250 20 17 9-6 3-16-9zm51-10 17 7-6 4-16-8zm-105 12 16 9-6 3-16-9z"
              fill="#ffe0a0"/>
        """,
    ),
    "marbles": (
        ("#905644", "#d48d5d", "#efbe7a"), (159, 38), "#e4ac71", "#62484a",
        "M-8 100 65 90l59 7 84-6 63 5 66-11v43H-8Z",
        """
        <path d="M0 57q54-30 105-15 71 10 128-16 37-10 95 5v71H0Z" fill="#b48060"/>
        <path d="M0 29 51 9l60 24H0Zm20 4h9v51h-9zm65 0h8v48h-8z" fill="#845b52"/>
        <path d="M0 82Q113 68 179 79t149-13v52H0Z" fill="#c39569"/>
        <path d="M266 54q-8-10 1-17 11-6 18 3l-2 15q13 4 19 24h-47q1-16 11-25zm45-3q-6-9 3-16 6-4 14-1v47h-25q1-19 8-30Z"
              fill="#77605b"/>
        """,
        """
        <path d="M39 70h57v25q-29 14-57 0zm173-11h57v32q-29 14-57 0z" fill="#92584e"/>
        <ellipse cx="67" cy="70" rx="29" ry="9" fill="#dfb48d"/>
        <ellipse cx="240" cy="59" rx="29" ry="8" fill="#d6aa80"/>
        <path d="M83 68h126v32q-63 24-126 0Z" fill="#285759"/>
        <path d="M89 84q56 19 114 0v10q-57 20-114 1Z" fill="#4d8e81"/>
        <path d="M106 81v23m80-22v23" stroke="#a7c4a7" stroke-width="5"/>
        <ellipse cx="146" cy="69" rx="63" ry="15" fill="#a4bda6"/>
        <path d="M92 66q16-11 50-11 29 0 53 9-51-8-103 2Z" fill="#eadab4"/>
        <ellipse cx="147" cy="70" rx="23" ry="8" fill="#233639"/>
        <path d="M222-9h34l-27 24-38 11-24 8-12 9q-7 5-11 0-4-4 2-10l9-7-22 6q-9 2-11-4-1-5 6-9l30-13 32-4Z"
              fill="#704638"/>
        <path d="M194 0 229 5l-10 9-29 10-25 6-13 10-4-2 12-12-9-4-21 5-3-3 34-15Z" fill="#bc805a"/>
        <path d="M217-7h57l-36 27-43-14Z" fill="#286968"/>
        <path d="m205 2 42 11-8 6-43-13Z" fill="#6caa98"/>
        <circle cx="147" cy="53" r="8" fill="#ffdb91" stroke="#a96537" stroke-width="1.5"/>
        <path d="M143 51q1-3 5-3" fill="none" stroke="#ffefd0" stroke-width="2.5" stroke-linecap="round"/>
        """,
    ),
    "intercept": (
        ("#343653", "#8a6579", "#d4947b"), (225, 34), "#af8580", "#4d3d52",
        "M-8 107 54 98l57 4 55-2 79 7 92-19v40H-8Z",
        """
        <path d="M0 40q38 12 75 10l81 14-79 2L0 56zm150-20 30-6 62 4-40 9zm88 43 52-9 38 4v15l-70 2z"
              fill="#9a7585"/>
        <ellipse cx="225" cy="34" rx="62" ry="42" fill="url(#scene-glow)"/>
        <path d="M0 91V77h22v-9h18v14h34v-9h24v7h38v-9h25v11h20V70h26v13h18V72h22v8h21V68h21v11h39v30H0Z"
              fill="#62506a"/>
        """,
        """
        <path d="M0 104V84h22v-7h16v15h16V78h24v12h19v14Zm124 0V86h13v-9h17v10h15v-9l12-26 12 26v12h21V77h22v13h16V76h22v12h13V72h20v8h21v27Z"
              fill="#2a253a"/>
        <path d="M80 10h60l-2 12q-7 18-7 39l6 43H83l6-43q0-21-7-39Z" fill="#202333"/>
        <path d="M86 16h48q-4 17-24 29-20-12-24-29Z" fill="#b0849a"/>
        <path d="M87 17h46l-3 7H90Z" fill="#876881"/>
        <path d="M83 12h53m-8 32-5 17 5 39M180 66h3" fill="none" stroke="#ae8390" stroke-width="2"/>
        <path d="M95 53h23m-24 8h23m-23 8h23m-24 8h25m-26 8h27m-28 8h28"
              fill="none" stroke="#d6a576" stroke-width="2" stroke-dasharray="2 6"/>
        <path d="M7 91h25m22-6h19m66 8h16m63-8h13m24 1h17m21-7h9" fill="none" stroke="#ce9d72"
              stroke-width="2" stroke-dasharray="3 4"/>
        <path d="M328 1q-61 4-104 33 49-24 104-26Z" fill="#edaa7d"/>
        <path d="M154 70q33-25 70-36-36 17-63 39Z" fill="#d0dbe5"/>
        <path d="m225 13 4 15 15-7-11 12 18 5-19 2 5 14-12-10-12 12 4-16-17-4 17-4-7-14 12 11z"
              fill="#ffc080"/>
        <path d="m224 21 4 10 10-1-8 6 4 9-9-5-8 6 3-10-8-4 10-1z" fill="#fff5cc"/>
        <path d="m192 24 6 3m44 23 7 5m-8-43 3-5m-43 42-5 5" fill="none" stroke="#ffd79f" stroke-width="2"/>
        """,
    ),
    "gate": (
        ("#a6c0ba", "#d0d8bd", "#f2dfaf"), (115, 25), "#c6b990", "#77776a",
        "M-8 78 24 71 63 77l87 7 98-9v20H-8Z",
        """
        <path d="M0 46Q37 32 78 45T161 44q34-10 83-7v43H0Z" fill="#a8ad8e"/>
        <path d="M0 63q68-9 121-11 62-2 123 9v27H0Z" fill="#929174"/>
        <path d="M108 88l43-35h40l49 35Z" fill="#c9b89a"/>
        """,
        """
        <path d="M0 51h42m-42 17h42m-39 8V43m25 33V43m196 7h20m-20 18h20m-5-25v31"
              fill="none" stroke="#455658" stroke-width="4"/>
        <path d="M43 81l7-39h10l-6 39Zm45 0-5-39h11l8 39Z" fill="#253537"/>
        <path d="M53 75l34-26m-31 1 37 25" fill="none" stroke="#344746" stroke-width="5"/>
        <path d="M44 24h55v25H44Z" fill="#26383a"/>
        <path d="M50 30h12v12H50Zm17 0h12v12H67Zm17 0h10v12H84Z" fill="#c5d5c5"/>
        <path d="M35 27 59 9h25l24 18Z" fill="#233234"/>
        <path d="M44 22 60 11h24l10 7H60Z" fill="#657a71"/>
        <path d="M104 81V39h13v42m94 0V39h13v42M101 35h126v13H101Z" fill="#27393b"/>
        <path d="M118 40h93" fill="none" stroke="#b0b083" stroke-width="3"/>
        <path d="M111 62h83" fill="none" stroke="#f9e5b6" stroke-width="8"/>
        <path d="M118 62h75" fill="none" stroke="#a1433d" stroke-width="8" stroke-dasharray="10 9"/>
        <path d="M110 8v34" fill="none" stroke="#28393e" stroke-width="4"/>
        <path d="M112 9q11-4 22-1t23 0v24q-12 4-23 1t-22 1Z" fill="#f9e5c5"/>
        <path d="M112 11q11-4 22-1t23 0m-45 10q11-4 22-1t23 0m-45 11q11-4 22-1t23 0"
              fill="none" stroke="#ac4945" stroke-width="4"/>
        <path d="M112 9q9-3 19-2v14q-10-1-19 2Z" fill="#2b4765"/>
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
        ("#e3b88e", "#f2ca99", "#f3d7ae"), (124, 28), "#c89c70", "#94705d",
        "M-8 76 32 73 67 79l44-2 54 5 84-8v20H-8Z",
        """
        <path d="M0 45 35 32l32 5 30-12 42 13 34-14 34 11 37-5v51H0Z" fill="#bd977e"/>
        <path d="M0 48h44v6h32v8h94l17-13h35v-7h22v46H0Z" fill="#c39973"/>
        <path d="M0 72q44-10 86-3 63 6 158-13v32H0Z" fill="#d9ab7b"/>
        """,
        """
        <path d="M58 74h97v8H58Z" fill="#614839"/>
        <path d="m67 77 19-57h26l28 57m-65-24h53m-47-15h39m-44 13 45 23m-40-1 43-22"
              fill="none" stroke="#382e30" stroke-width="7" stroke-linejoin="round"/>
        <path d="M79 15h43v13H79Z" fill="#382e30"/>
        <circle cx="101" cy="15" r="12" fill="#382e30"/>
        <circle cx="101" cy="15" r="5" fill="#e6b982"/>
        <path d="M102 29v44" fill="none" stroke="#654a3c" stroke-width="4"/>
        <path d="M3 48h37l-4 13h-24Z" fill="#654137"/>
        <path d="M4 49h34l-3 8H10Zm34 7h13l10 10v8H12V62h24Z" fill="#d29a49"/>
        <path d="M43 59h7l5 7H42Z" fill="#443e38"/>
        <path d="M10 72h51" stroke="#4b3935" stroke-width="5"/>
        <circle cx="20" cy="75" r="7" fill="#382e30"/><circle cx="49" cy="75" r="7" fill="#382e30"/>
        <path d="M147 51h8l12-15h38l12 12 9 4v11h-79Z" fill="#354740"/>
        <path d="M170 39h14v10h-21Zm19 0h14l9 10h-23Z" fill="#abc1b7"/>
        <path d="M173 32h19v5h-19Z" fill="#456b7f"/>
        <path d="M148 54h75" stroke="#aeb090" stroke-width="4"/>
        <circle cx="160" cy="63" r="7" fill="#382e30"/><circle cx="212" cy="63" r="7" fill="#382e30"/>
        """,
    ),
    "guayaquil": (
        ("#9cabbc", "#b5c6cb", "#d4dbcd"), (119, 32), "#9db8be", "#518199",
        "M-8 78 30 77l56 5 41-4 43 3 44-5 38 2v17H-8Z",
        """
        <path d="M0 45V27h28v8h13v-5h25v8h24v-9h27v13h38V30h18v13h71v45H0Z" fill="#8b9fa9"/>
        <path d="M0 50q54-6 119-4 53-5 125 2v40H0Z" fill="#6a98aa"/>
        """,
        """
        <path d="M93 52l31-9 32 1 65 44H29Z" fill="#79a6b7"/>
        <path d="m92 58 38-13h12l-21 15-17 8-21 20H42Zm70-8 19 5 55 33h-56Z" fill="#a1bec5"/>
        <path d="M87 49V35l20-11 24 10v14Z" fill="#546677"/>
        <path d="m82 36 24-15 29 13-6 5-22-11-20 12Z" fill="#424e60"/>
        <path d="M149 37v14l24 7 2-20-15-11Z" fill="#67777f"/>
        <path d="M12 61V34l45-18 40 20v27L68 70Z" fill="#b88167"/>
        <path d="M57 21l40 15v28l-40 5Z" fill="#d9ae85"/>
        <path d="M5 35 55 11l47 23-7 8-38-20-44 20Z" fill="#39465a"/>
        <path d="M24 43h17v14H24Zm39-4h19v14H63Zm-9 17h14v13H54Z" fill="#36485a"/>
        <path d="M162 58V42l33-19 37 18v27l-30 1Z" fill="#947a79"/>
        <path d="M193 29l39 12v27l-39-5Z" fill="#bba18c"/>
        <path d="M155 43l39-24 46 22-10 6-35-17-33 19Z" fill="#3b4d61"/>
        <path d="M172 44h13v12h-13Zm29-1h16v12h-16Z" fill="#43566a"/>
        <path d="M10 62q43 8 87 0l-21 13-59-5Zm158-5q35 8 76 9v10l-53-6Z" fill="#618b9f"/>
        <path d="M5 72q39 8 91-1m-70 11 49-3m21-17 47-4m-18-7 30 1m24 18 55 5"
              fill="none" stroke="#c5dce0" stroke-width="3.5" stroke-linecap="round"/>
        <path d="M42 65q11-4 22 0m43-10q9-4 19-1m-19 15q14-4 26-1"
              fill="none" stroke="#dce4df" stroke-width="2.5" stroke-linecap="round"/>
        <path d="m45 6-8 14m60-15-10 17m38-15-10 18m39-17-10 18m24-9-10 17m-17-1-10 17"
              stroke="#617d92" stroke-width="3.5" opacity=".83"/>
        <path d="m18 37-9 15m42-16-8 16m61-23-9 16m83-11-9 14m53-2-9 16m25-21-9 16"
              stroke="#e4edef" stroke-width="3.5" opacity=".85"/>
        """,
    ),
    "tents": (
        ("#a4a9b8", "#c4bdc0", "#e4cbbb"), (102, 26), "#9b9eb3", "#536982",
        "M-8 79Q28 76 64 80l45 4 33-5 42 1 29-4 39 2v19H-8Z",
        """
        <path d="M0 43 36 36l44 6 39-7 29 6 44-7 52 5v49H0Z" fill="#9a91a1"/>
        <path d="M0 51Q68 46 125 49q66-7 119-4v43H0Z" fill="#648299"/>
        <path d="M7 66q34-10 80-5m49 6q53-11 104-6M9 81l37-4m108 6 82-7"
              fill="none" stroke="#a9b6c3" stroke-width="4"/>
        """,
        """
        <path d="M138 55l24-30 32 3 27 28-52 7Z" fill="#4b4f62"/>
        <path d="m145 54 18-23 29 2 21 22-45 4Z" fill="#be987f"/>
        <path d="m145 54 18-23 5 28Z" fill="#e1be96"/>
        <path d="m152 56 9-17 5 18Z" fill="#594d5c"/>
        <path d="M13 65 59 13l48 7 43 44-52 8Z" fill="#3c455e"/>
        <path d="M21 63 62 19l42 6 38 39-45 4Z" fill="#b58e78"/>
        <path d="M21 63 62 19l35 49Z" fill="#f3d5a5"/>
        <path d="M40 65 62 33l21 35Z" fill="#403c50"/>
        <path d="M62 33v34" stroke="#c4987e" stroke-width="3"/>
        <path d="M62 19 97 68" stroke="#f8e4bd" stroke-width="4"/>
        <path d="M18 68q30 5 72 2l-17 12-36-3Zm82 1 39-5-13 12-32 5Z" fill="#8d8a9e"/>
        <path d="M7 67q36-2 63 3t64-3m-113 9q26 4 54 2m-38 7 32-2m72-24 64-3m-94 21 30-5"
              fill="none" stroke="#b9ccd2" stroke-width="3" stroke-linecap="round"/>
        """,
    ),
    "road": (
        ("#a9c5b5", "#c7d6af", "#efe0ae"), (137, 28), "#b0a981", "#897d62",
        "M-8 80 36 81l41 4 61-3 46-5 67 1v19H-8Z",
        """
        <path d="M0 45q30-10 57-6 34-11 60-5 36 6 69-9 28-9 58 1v62H0Z" fill="#a6b797"/>
        <path d="M0 53 53 46l52 5 62-12 77-4v53H0Z" fill="#789d87"/>
        <path d="M1 88q69-26 139-36l78-13 26 11Q148 63 111 88Z" fill="#d3bd91"/>
        <path d="m11 84 91-24 61-10-48 11-71 27Z" fill="#e0cda6"/>
        """,
        """
        <path d="M180 57V37h7v20m41 0V37h7v20m-58-15h61v-7h-61Z" fill="#384e4b"/>
        <path d="m176 36 11-9h40l11 9Z" fill="#344844"/>
        <path d="M205 57V40h21v17Z" fill="#53655a"/>
        <path d="M210 43h12v7h-12Z" fill="#d8d8b0"/>
        <path d="M182 51h22" stroke="#f5e4b4" stroke-width="4"/>
        <path d="M184 51h20" stroke="#a85640" stroke-width="4" stroke-dasharray="5 5"/>
        <path d="M164 39q-3-5 2-8 6-2 8 4l-2 5 4 5-1 6 7 6-4 3-7-6-6 6-4-2 5-10-4-3Z" fill="#384c49"/>
        <path d="M160 40l-6 2 1 10 8-1 4-6Z" fill="#b77d50"/>
        <path d="M136 35q-5-5-1-10 7-5 12 2l-1 8 5 8-2 9 10 7-4 5-13-8-8 11-6-4 8-15-6-6Z" fill="#3e4c4c"/>
        <path d="M130 35l-9 2-3 13 12 3 7-10Z" fill="#b68e54"/>
        <path d="M106 31q-5-5-4-12 3-7 12-5 8 4 5 12l-3 6 6 7 3 14-4 5 10 11-6 6-14-12-6 14-8-2 5-23-5-12Z"
              fill="#46545b"/>
        <path d="M106 35l10-1 7 12-8 9-13-6Z" fill="#80594b"/>
        <path d="M102 34l-12 1-7 16 12 6 12-9Z" fill="#ca9c5e"/>
        <path d="M68 28q-7-6-5-13 4-10 15-7 8 4 6 13l-5 8 8 8 6 13-4 7-8-10 1 12 12 15-7 7-17-17-11 17-10-2 12-26-7-12Z"
              fill="#283d42"/>
        <path d="m70 32 10-1 7 11-10 12-14-7Z" fill="#587a75"/>
        <path d="M62 30q-10-4-17 1l-9 18q1 8 11 11l16-2 10-14Z" fill="#bf8150" stroke="#594c3f" stroke-width="3"/>
        <path d="m47 32-7 19m19-16-8 22" fill="none" stroke="#efd299" stroke-width="4"/>
        """,
    ),
}


def illustration(name, x, y, w, h, seed):
    sky, glow, rim, shadow, foreground, artwork, *subjects = SCENES[name]
    # Local IDs are unique even when all scenes share one SVG document.
    prefix = f"scene-{name}"
    artwork = artwork.replace("#scene-glow", f"#{prefix}-glow")
    gx, gy = glow
    focal_layer = f'<g class="scene-subjects">{subjects[0]}</g>' if subjects else ""
    levels = "0 .09 .18 .27 .36 .45 .55 .64 .73 .82 .91 1"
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
      <feDisplacementMap in="SourceGraphic" in2="noise" scale="3" xChannelSelector="R" yChannelSelector="G" result="warp"/>
      <feGaussianBlur in="warp" stdDeviation=".45" result="brush"/>
      <feDiffuseLighting in="noise" surfaceScale="1.15" diffuseConstant="1.06" lighting-color="#fff" result="relief">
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
    {focal_layer}
  </g>
</svg>'''
