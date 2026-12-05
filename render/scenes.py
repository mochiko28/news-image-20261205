"""Panoramic SVG illustrations with shared inks, lighting and landscape gradients."""

DEFS = """
<linearGradient id="night-sky" x2=".33" y2="1">
  <stop stop-color="#151f35"/><stop offset=".64" stop-color="#30445e"/>
  <stop offset="1" stop-color="#757784"/>
</linearGradient>
<linearGradient id="day-sky" x2=".34" y2="1">
  <stop stop-color="#9eb8bc"/><stop offset=".76" stop-color="#e1d7bc"/>
  <stop offset="1" stop-color="#f4e4c7"/>
</linearGradient>
<linearGradient id="warm-sky" x2=".4" y2="1">
  <stop stop-color="#a9a99a"/><stop offset=".7" stop-color="#e2c69c"/>
  <stop offset="1" stop-color="#f3dfb5"/>
</linearGradient>
<linearGradient id="storm-sky" x2=".31" y2="1">
  <stop stop-color="#3b4c61"/><stop offset="1" stop-color="#9baeb1"/>
</linearGradient>
<linearGradient id="night-water" x2=".44" y2="1">
  <stop stop-color="#354e66"/><stop offset=".52" stop-color="#526e7d"/>
  <stop offset="1" stop-color="#223b51"/>
</linearGradient>
<linearGradient id="sea" x2=".32" y2="1">
  <stop stop-color="#8ca9a6"/><stop offset=".42" stop-color="#5d878a"/>
  <stop offset="1" stop-color="#2a4b63"/>
</linearGradient>
<linearGradient id="earth" x2=".27" y2="1">
  <stop stop-color="#dfc6a1"/><stop offset=".62" stop-color="#aa9681"/>
  <stop offset="1" stop-color="#786d68"/>
</linearGradient>
<linearGradient id="ridge" x2=".37" y2="1">
  <stop stop-color="#a9ae93"/><stop offset="1" stop-color="#586e6b"/>
</linearGradient>
<linearGradient id="asphalt" x2=".23" y2="1">
  <stop stop-color="#8e9493"/><stop offset="1" stop-color="#424e5d"/>
</linearGradient>
<linearGradient id="metal" x2=".76" y2="1">
  <stop stop-color="#e8e5d5"/><stop offset=".53" stop-color="#a3b5b8"/>
  <stop offset="1" stop-color="#607683"/>
</linearGradient>
<linearGradient id="midnight-ink" x2=".79" y2="1">
  <stop stop-color="#455c6b"/><stop offset="1" stop-color="#172438"/>
</linearGradient>
<linearGradient id="red-enamel" x2=".86" y2=".6">
  <stop stop-color="#c07869"/><stop offset=".56" stop-color="#962e35"/>
  <stop offset="1" stop-color="#542c3b"/>
</linearGradient>
<linearGradient id="brass" x2=".78" y2="1">
  <stop stop-color="#f6dfac"/><stop offset=".45" stop-color="#e4b972"/>
  <stop offset="1" stop-color="#9f674f"/>
</linearGradient>
<linearGradient id="ember-trail">
  <stop stop-color="#c07869" stop-opacity="0"/><stop offset=".74" stop-color="#d98e71" stop-opacity=".7"/>
  <stop offset="1" stop-color="#f6dfac"/>
</linearGradient>
<linearGradient id="incoming-trail" href="#ember-trail" x1="1" x2="0"/>
<radialGradient id="shadow">
  <stop stop-color="#172438" stop-opacity=".58"/><stop offset=".54" stop-color="#172438" stop-opacity=".34"/>
  <stop offset="1" stop-color="#172438" stop-opacity="0"/>
</radialGradient>
<radialGradient id="sky-glow">
  <stop stop-color="#f6dfac" stop-opacity=".46"/><stop offset="1" stop-color="#f6dfac" stop-opacity="0"/>
</radialGradient>
<radialGradient id="burst-glow">
  <stop stop-color="#fff1cc"/><stop offset=".25" stop-color="#f2c887" stop-opacity=".9"/>
  <stop offset=".64" stop-color="#c07869" stop-opacity=".43"/><stop offset="1" stop-color="#962e35" stop-opacity="0"/>
</radialGradient>
<radialGradient id="smoke" cx=".32" cy=".32" r=".74">
  <stop stop-color="#9a9b94"/><stop offset=".57" stop-color="#606673"/><stop offset="1" stop-color="#303c4e"/>
</radialGradient>
<radialGradient id="marble" cx=".32" cy=".27" r=".78">
  <stop stop-color="#fff5d9"/><stop offset=".43" stop-color="#e8d6a5"/><stop offset="1" stop-color="#997057"/>
</radialGradient>
<g id="person">
  <ellipse cy="-15" rx="3.6" ry="4.4"/>
  <path d="M-5-9Q0-12 5-9l3 14-3 1-2-9 1 11 3 12H2L0 9l-3 11h-5l4-15 1-8-3 9-3-1z"/>
</g>
<g id="guard">
  <path d="M-5-12v-5q4-7 9-1l2 6H3v4h-6v-4z"/>
  <path d="M-6-7q6-5 12 0l3 16H5l2 14H2L0 11l-2 12h-5l2-15h-4z"/>
  <path d="M-6-2l12 11m-4-14 8 12" fill="none" stroke="#7b867a" stroke-width="2"/>
</g>
<g id="drum">
  <path d="M-21 0h42v28c0 9-42 9-42 0z" fill="currentColor"/>
  <path d="M-21 3h42v25c0 9-42 9-42 0z" fill="url(#shadow)" opacity=".44"/>
  <path d="M-21 6c4 8 38 8 42 0m-42 17c4 8 38 8 42 0" fill="none" stroke="#eadcc0" stroke-opacity=".55" stroke-width="2.4"/>
  <path d="M-17 7v20" fill="none" stroke="#f5e5c3" stroke-opacity=".3" stroke-width="2"/>
  <ellipse rx="21" ry="7" fill="url(#metal)"/>
  <ellipse rx="8" ry="3.4" fill="#172438"/>
  <path d="M-20 1q5-6 17-7" fill="none" stroke="#f5e5c3" stroke-width="1.5"/>
</g>
<path id="uav-silhouette" d="M-14 0h10l2-6h4l2 6h10l-9 5-2-1v4h-6V4l-2 1z"/>
<g id="suv">
  <path d="M1 12l13-5 12-12h33L72 6l12 3 2 9-4 8H1z" fill="url(#midnight-ink)"/>
  <path d="M28-2h30l10 9H18z" fill="#a2b1af"/>
  <path d="M44-3v12M25 8l-5 7m48-7 5 7" stroke="#344859" stroke-width="3"/>
  <path d="M4 13q38 2 77-2" fill="none" stroke="#788d94" stroke-width="1.6"/>
  <path d="M1 16h9m65 0h9" stroke="#f6dfac" stroke-width="3"/>
  <path d="M37 17h26" stroke="#172438" stroke-width="2"/>
  <circle cx="17" cy="25" r="7.5" fill="#172438"/><circle cx="68" cy="25" r="7.5" fill="#172438"/>
  <circle cx="17" cy="25" r="3" fill="#87969a"/><circle cx="68" cy="25" r="3" fill="#87969a"/>
</g>
"""

SCENES = {
    "dam": ("night-sky", """
      <ellipse cx="68" cy="40" rx="89" ry="32" fill="url(#sky-glow)" opacity=".42"/>
      <path d="M0 47l38-5 20 3 23-5 21 6 27-6 35 6 35-6 41 3v32H0z" fill="#44596a"/>
      <path d="M0 56V43h15v-5h12v16h11V44h12v-9q-2-4 3-7l3-6 3 6q5 3 3 7v15h6V29q-3-5 4-9l3-8 3 8q7 4 4 9v21h8V37q-2-4 3-7l3-7 3 7q5 3 3 7v13h9V40h12v14h9v-8h17v17H0z"
            fill="#172438"/>
      <path d="M55 39v6m20-13v8m21 1v4M19 45h4m91 1h6m16 5h6m-105-2h6"
            fill="none" stroke="#e4b972" stroke-width="2.4"/>
      <path d="M0 57q68 2 126-7 59-9 114-5v30H0z" fill="url(#night-water)"/>
      <path d="M7 64h32m5 5h36m108-16h29m-21 6h40m-40 12h30"
            fill="none" stroke="#9db5b9" stroke-opacity=".54" stroke-width="1.7"/>
      <ellipse cx="130" cy="68" rx="79" ry="9" fill="url(#shadow)"/>
      <path d="M35 70l39-21 108 7 20 8-7 11-117-8-18 8H39z" fill="url(#metal)"/>
      <path d="M35 70l39-21 108 7 20 8-6 3-121-12-35 17z" fill="#dae0d5"/>
      <path d="M75 55l121 12-4 8-117-8-16 8H41z" fill="url(#midnight-ink)"/>
      <path d="M95 57l-4 12m24-10-4 12m25-10-4 12m25-10-4 12m24-10-4 10"
            fill="none" stroke="#a2b1b7" stroke-width="4.5"/>
      <path d="M91 70q8 2 11 5m11-3q9 1 12 3m11-1 8 1"
            fill="none" stroke="#c3d5cb" stroke-width="2.6"/>
      <path d="M16 1Q52 3 101 19L90 17Q43 6 16 1zm89 0q34 1 60 15l-12-3Q123 3 105 1z"
            fill="url(#ember-trail)"/>
      <path d="M92 16l9 3m56-6 8 3" fill="none" stroke="#f6dfac" stroke-width="2.5" stroke-linecap="round"/>
      <g fill="#a9b9bc" stroke="#172438" stroke-width="1">
        <use href="#uav-silhouette" transform="translate(39 24) scale(.83)"/>
        <use href="#uav-silhouette" transform="translate(123 29) scale(1.1)"/>
        <use href="#uav-silhouette" transform="translate(153 27) scale(.55)"/>
      </g>
    """),
    "marbles": ("warm-sky", """
      <ellipse cx="63" cy="22" rx="91" ry="38" fill="url(#sky-glow)"/>
      <path d="M0 40q28-11 58-3 43-15 86-2 35-10 96 0v40H0z" fill="url(#ridge)"/>
      <path d="M0 54q58-11 118-5 81-12 122-5v31H0z" fill="url(#earth)"/>
      <path d="M0 18l45-7 35 11v4H0zm17 8h3v25h-3zm50 0h3v20h-3z" fill="#875e58"/>
      <path d="M3 20l42-9 35 11-34-6z" fill="#c07869"/>
      <ellipse cx="186" cy="65" rx="55" ry="9" fill="url(#shadow)"/>
      <use href="#person" transform="translate(226 47) scale(.65)" fill="#626f6b"/>
      <use href="#person" transform="translate(210 48) scale(.73)" fill="#4f6065"/>
      <use href="#person" transform="translate(191 48) scale(.79)" fill="#725451"/>
      <use href="#person" transform="translate(171 49) scale(.87)" fill="#3f5861"/>
      <use href="#person" transform="translate(150 49) scale(.96)" fill="#304252"/>
      <ellipse cx="83" cy="70" rx="79" ry="11" fill="url(#shadow)"/>
      <use href="#drum" transform="translate(34 46) scale(.9 .8)" color="#98424a"/>
      <use href="#drum" transform="translate(125 44) scale(.89 .8)" color="#4b687d"/>
      <use href="#drum" transform="translate(79 47) scale(1.03 .85)" color="#4d7368"/>
      <path d="M77 0h25l-5 9-3 13-12 8q-4 2-6-1l6-8-9 4q-5 1-5-3l8-9z" fill="#6d494b"/>
      <path d="M77 0h20l-7 13-12 5-7 6-3-2 8-9z" fill="#ac7562"/>
      <path d="M85 0h17l-4 10-18-1z" fill="url(#red-enamel)"/>
      <circle cx="79" cy="35" r="5" fill="url(#marble)" stroke="#76544f" stroke-width="1.1"/>
      <path d="M79 42v2" fill="none" stroke="#f5e5c3" stroke-width="1.3" stroke-linecap="round"/>
    """),
    "intercept": ("night-sky", """
      <ellipse cx="55" cy="44" rx="87" ry="35" fill="url(#sky-glow)" opacity=".45"/>
      <path d="M0 52V44h14v-5h8v10h9V38h9v12h8V43h12v10h25V42h8v10h14V39h9v13h13V44h13v9h15v22H0z"
            fill="#536879"/>
      <path d="M0 64v-9h16v-6h12v10h7l6-24 7 24h11l2-33 2-15q9 18 18 0l3 15 2 35h11V50h13v10h12V47h12v13h17v15H0z"
            fill="#172438"/>
      <path d="M63 29q9 8 19 0m-16 9h14m-15 7h16m-18 8h19M39 52h4m80 1h8m-114 3h8"
            fill="none" stroke="#e4b972" stroke-width="2"/>
      <circle cx="41" cy="42" r="2.8" fill="#e4b972"/>
      <path d="M0 66q51-6 103-3 69-12 137-15v27H0z" fill="url(#night-water)"/>
      <path d="M49 70h36m-10 4h34m32-10h23m26 7h39m-8-25h15"
            fill="none" stroke="#a2b7b8" stroke-width="1.6" opacity=".55"/>
      <ellipse cx="201" cy="68" rx="49" ry="8" fill="url(#shadow)" transform="rotate(-14 201 68)"/>
      <path d="M144 75l34-14 29-4 33-12v11l-31 11-29 3-9 5z" fill="#172438"/>
      <path d="M144 75l34-14 29-4 33-12v4l-32 13-29 4-19 9z" fill="#adb7ab"/>
      <path d="M207 61V33l-25 8 15 6h10m-24-5v11m37 3V37h16v13"
            fill="none" stroke="#172438" stroke-width="3.5" stroke-linejoin="round"/>
      <path d="M183 63h6m34-11 6-2" fill="none" stroke="#e4b972" stroke-width="2.3"/>
      <path d="M182 0q-51 3-75 22l13-5q33-15 62-17z" fill="url(#incoming-trail)"/>
      <path d="M74 47q11-15 33-24" fill="none" stroke="#c0d2cc" stroke-width="2.4"/>
      <path d="M134 8l-4 5-12 4-2-3 11-6z" fill="#f6dfac"/>
      <ellipse cx="106" cy="22" rx="29" ry="22" fill="url(#burst-glow)"/>
      <path d="M104 7l4 10 14-5-9 9 13 5-15 1 3 11-9-9-10 7 4-10-12-4 13-2z" fill="#fff1cc"/>
      <path d="M93 11l4 4m21 13 7 4m-19 1 1 8m20-25 6-4"
            fill="none" stroke="#efb582" stroke-width="1.5" stroke-linecap="round"/>
    """),
    "gate": ("day-sky", """
      <path d="M0 42q32-15 59-6 27-11 56 0 46-17 75 0 26-6 50 1v38H0z" fill="url(#ridge)"/>
      <path d="M0 57h240v18H0z" fill="url(#earth)"/>
      <path d="M40 75l56-26h52l52 26z" fill="url(#asphalt)"/>
      <path d="M0 46h61m113 0h66M0 61h64m110 0h66M14 44v19m18-19v19m18-19v19m143-19v19m18-19v19m18-19v19"
            fill="none" stroke="#455965" stroke-width="2.7"/>
      <ellipse cx="125" cy="69" rx="80" ry="9" fill="url(#shadow)"/>
      <path d="M65 33h22v37H65zm86 0h22v37h-22z" fill="url(#earth)" stroke="#55636a" stroke-width="2"/>
      <path d="M65 35h8v35h-8zm86 0h8v35h-8z" fill="#e9d4af"/>
      <path d="M57 32l31-13h68l25 13-7 7H64z" fill="url(#midnight-ink)"/>
      <path d="M57 32l31-13h68l-2 4H90l-22 9z" fill="#829aa0"/>
      <path d="M93 54h28v16H93z" fill="#26394c"/>
      <path d="M98 56h16v7H98z" fill="#a2b1af"/>
      <path d="M56 66h10v7H54zm117 0h12l2 7h-14z" fill="#566570"/>
      <path d="M169 65l-79-7" stroke="#f3e3c2" stroke-width="5"/>
      <path d="M167 65l-75-7" stroke="#962e35" stroke-width="5" stroke-dasharray="9 6"/>
      <path d="M170 63v10" stroke="#283b4b" stroke-width="4"/>
      <path d="M194 47V5" stroke="#35485a" stroke-width="2.4"/>
      <path d="M194 6q15-5 30-1v18q-15-4-30 1z" fill="#f2e2c4"/>
      <path d="M194 8q15-5 30-1m-30 7q15-5 30-1m-30 7q15-5 30-1"
            fill="none" stroke="#962e35" stroke-width="2.5"/>
      <path d="M194 6q5-2 12-2v9l-12 2z" fill="#334a62"/>
    """),
    "droneboat": ("day-sky", """
      <path d="M0 18q93-3 240-1v58H0z" fill="url(#sea)"/>
      <path d="M157 16q-23 11-48 17Q76 42 51 75h189V16z" fill="url(#earth)"/>
      <path d="M157 17q-23 10-48 16Q76 42 51 75" fill="none" stroke="#d9e3d0" stroke-width="5.2"/>
      <path d="M135 19Q114 27 94 34M73 43Q48 56 39 75M0 32h42m-28 7h29m-30 16h22"
            fill="none" stroke="#c7d8ce" stroke-width="1.8" opacity=".7"/>
      <path d="M178 19q28-3 62 0v4z" fill="#7f8579"/>
      <ellipse cx="206" cy="63" rx="35" ry="8" fill="url(#shadow)"/>
      <use href="#guard" transform="translate(219 45) scale(.9)" fill="#34464a"/>
      <use href="#guard" transform="translate(198 43) scale(.81)" fill="#475a55"/>
      <g transform="translate(123 51) rotate(-11)">
        <ellipse cx="2" cy="13" rx="64" ry="16" fill="url(#shadow)"/>
        <path d="M-56-10l8-7h69L56-2 26 15l-74 4-8-7z" fill="url(#midnight-ink)"/>
        <path d="M-55-12l7-7h69L56-4 24 11h-72l-7-6z" fill="url(#metal)"/>
        <path d="M-45-14h64l31 10M-43 7h62l19-7" fill="none" stroke="#e9e4d5" stroke-width="2"/>
        <path d="M-24-12h22L12-4 1 4h-28z" fill="#506777"/>
        <path d="M-21-12h18l7 4h-24z" fill="#91a5a8"/>
        <path d="M-43-6h10v8h-10zm61-1h11v5H18z" fill="#374d5e"/>
        <path d="M-48 11h17" stroke="#962e35" stroke-width="2.5"/>
      </g>
    """),
    "blackout": ("night-sky", """
      <ellipse cx="84" cy="45" rx="104" ry="33" fill="url(#sky-glow)" opacity=".33"/>
      <path d="M0 52V33h19v9h14v-9h23v7h12v-9h18v14h21v-9h27v11h21v-9h16v7h23v-6h29v7h17v28H0z"
            fill="#465a6a"/>
      <path d="M0 48l240 2v25H0z" fill="url(#asphalt)"/>
      <path d="M0 60h240v15H0z" fill="url(#shadow)"/>
      <path d="M4 75V44h25v31zm31 0V16h45v59zm52 0V27h37v48zm44 0V43h27v32zm78 0V32h31v43z"
            fill="url(#midnight-ink)" stroke="#172438" stroke-width="1.8"/>
      <path d="M35 16h45v4H35zM87 27h37v4H87zM209 32h31v4h-31z" fill="#687987"/>
      <path d="M43 28h32m-32 13h32m-32 13h32m-32 13h32m21-27h22m-22 12h22m-22 12h22m112-20h-13m13 12h-13m13 12h-13"
            fill="none" stroke="#72808c" stroke-opacity=".5" stroke-width="4.5" stroke-dasharray="5 6"/>
      <path d="M43 41h5m17 13h5m26-14h5m11 24h5m100-8h5" stroke="#e4b972" stroke-width="4.5"/>
      <path d="M0 25Q77 42 161 31m31-1q24-4 48-17M0 16q79 19 158 6m35 0q23-2 47-15"
            fill="none" stroke="#869aab" stroke-width="1.35"/>
      <path d="M153 75l19-62h8l22 62m-43-19h36m-32-15h27m-32-11h36m-38-8h40m-28 8 23 26-37 19m30-45-23 26 39 19"
            fill="none" stroke="#a0aeb4" stroke-width="3" stroke-linejoin="round"/>
      <circle cx="176" cy="14" r="2.8" fill="#c07869"/>
    """),
    "bitcoin": ("warm-sky", """
      <path d="M0 0h240v75H0z" fill="#e8dfc9" opacity=".47"/>
      <path d="M0 15h240M0 32h240M0 49h240M0 66h240M31 0v75m35-75v75m35-75v75m35-75v75m35-75v75m35-75v75"
            fill="none" stroke="#758584" stroke-opacity=".33" stroke-width="1.1"/>
      <path d="M17 18l34 6 19-9 32 18 20-4 21 15 28-3 23 13 28 8v13H17z"
            fill="url(#red-enamel)" opacity=".14"/>
      <path d="M17 18l34 6 19-9 32 18 20-4 21 15 28-3 23 13 28 8m-17-1 17 1-5-13"
            fill="none" stroke="#962e35" stroke-width="4.7" stroke-linecap="round" stroke-linejoin="round"/>
      <ellipse cx="143" cy="64" rx="45" ry="10" fill="url(#shadow)"/>
      <ellipse cx="147" cy="35" rx="28" ry="27" fill="#846049"/>
      <ellipse cx="141" cy="33" rx="28" ry="27" fill="url(#brass)" stroke="#f2d39e" stroke-width="2"/>
      <ellipse cx="141" cy="33" rx="22" ry="21" fill="none" stroke="#9a684b" stroke-width="1.7"/>
      <path d="M131 21h12c11 0 11 12 0 12h-9m9 0c13 0 12 12 1 12h-13m4-24v24m4-30v6m6-6v6m-6 24v6m6-6v6"
            fill="none" stroke="#593945" stroke-width="3.7" stroke-linecap="round"/>
    """),
    "podium": ("night-sky", """
      <path d="M0 0h240v62H0z" fill="url(#midnight-ink)"/>
      <path d="M27 0h186v61H27z" fill="#40596d"/>
      <path d="M28 0h184v62H28z" fill="url(#sky-glow)" opacity=".37"/>
      <path d="M34 10h17v16H34zm35 16h17v16H69zm18-16h17v16H87zm65 16h17v16h-17zm35-16h17v16h-17z" fill="#759d9d"/>
      <path d="M51 10h18v16H51zM34 26h17v16H34zm52 16h18v16H86zm83-32h18v16h-18zm18 16h17v16h-17z" fill="#5f7f93"/>
      <path d="M51 26h18v16H51zm101-16h17v16h-17zm17 32h18v16h-18z" fill="#9bb5b2"/>
      <path d="M28 0v62M212 0v62" stroke="#87989f" stroke-width="2"/>
      <path d="M0 61h240v14H0z" fill="url(#asphalt)"/>
      <ellipse cx="126" cy="72" rx="77" ry="9" fill="url(#shadow)"/>
      <path d="M78 54q3-15 29-18l3-7h20l3 8q23 2 28 17z" fill="#19283b"/>
      <path d="M109 32l-3-9q-3-12 7-16 13-5 19 7l-2 15-5 7h-9z" fill="url(#midnight-ink)"/>
      <path d="M108 26q-4-14 5-18l7-1m-11 32-12 5" fill="none" stroke="#d0a791" stroke-width="2.2"/>
      <path d="M114 37l6 10 8-10-4 1-4-2-4 2z" fill="#d9c7a9"/>
      <path d="M99 49l-8-13h-9m61 13 8-13h9" fill="none" stroke="#172438" stroke-width="3" stroke-linecap="round"/>
      <path d="M75 49h91l-12 26H87z" fill="url(#metal)"/>
      <path d="M75 49h91l-3 4H77z" fill="#f2e2c4"/>
      <path d="M89 56h62l-3 5 3 5-3 5 2 4H93l2-4-3-5 2-5z" fill="url(#red-enamel)"/>
    """),
    "tanker": ("day-sky", """
      <path d="M0 35q24-3 40 1 38-6 72 0 32-4 72 0 29-3 56-1v5H0z" fill="#a3aaa0"/>
      <path d="M0 38h240v37H0z" fill="url(#sea)"/>
      <path d="M1 44h30m165-1h44m-37 12h29m-217 4h24m142 13h50"
            fill="none" stroke="#cbdacf" stroke-width="1.8" opacity=".62"/>
      <path d="M95 47q-14-10-4-18-10-8 0-15 6-4 15-1 5-12 19-11 12 0 16 6 17-9 30 0 23-3 30 10 8 1 15 7-15 2-25-2-11 7-29 1-15 9-33 4-5 12-21 9l-5 10z"
            fill="url(#smoke)"/>
      <path d="M94 29q5-8 16-4m5-10q12-6 25 0m14-3q9-4 19 0"
            fill="none" stroke="#a2a39a" stroke-opacity=".63" stroke-width="2.6" stroke-linecap="round"/>
      <ellipse cx="122" cy="66" rx="109" ry="10" fill="url(#shadow)"/>
      <path d="M17 51h203l-29 18H43z" fill="url(#red-enamel)"/>
      <path d="M17 48h203l-12 9H30z" fill="url(#midnight-ink)"/>
      <path d="M35 30h36v18H35z" fill="url(#metal)"/>
      <path d="M39 31h28v5H39zM49 30V20h8v10m31 18v-6h90v6"
            fill="#435868"/>
      <path d="M76 47h116m-85-7v8m23-8v8m23-8v8m22-8v8" fill="none" stroke="#dfc8a5" stroke-width="2"/>
      <path d="M96 45l4-9 4 8z" fill="#dc9d6a"/>
      <path d="M12 63q15 0 30 6h52m41 3h56l26-10h18"
            fill="none" stroke="#b2c9c3" stroke-width="2.5"/>
    """),
    "mine": ("warm-sky", """
      <ellipse cx="59" cy="24" rx="77" ry="35" fill="url(#sky-glow)"/>
      <path d="M0 43l35-17 25 10 41-23 39 24 34-18 66 25v31H0z" fill="url(#ridge)"/>
      <path d="M0 52l46-24 24 11 17 13 31-9 28 6 51-19 43 19v26H0z" fill="url(#earth)"/>
      <path d="M46 28l24 11 17 13-30-6zm55-15 39 24-22 6zm96 17 43 19v14l-29-13z" fill="#9a7a6c"/>
      <path d="M46 28l-6 15 23-4zm55-15-10 16 19-5zm96 17-11 19 23-12z" fill="#e0c8a3"/>
      <path d="M0 65l55-11 33 8 68-6 30 5 54-4v18H0z" fill="url(#earth)"/>
      <ellipse cx="120" cy="69" rx="70" ry="10" fill="url(#shadow)"/>
      <path d="M18 69v-9l9-6h37l9 7v8zm150 1V59l12-8h24l11 9v10z" fill="#665952"/>
      <path d="M27 54h37l9 7H18zm153-3h24l10 8h-46z" fill="#a47a66"/>
      <path d="M77 72l27-55h31l23 55M85 57h67M95 38h49m-40-21 39 21-58 19 70 15m-22-55L95 38l55 19-72 15"
            fill="none" stroke="#223749" stroke-width="4.1" stroke-linejoin="round"/>
      <path d="M77 72l27-55h31M95 38h48" fill="none" stroke="#b5b6a3" stroke-width="1.3"/>
      <circle cx="119" cy="15" r="9" fill="url(#brass)" stroke="#223749" stroke-width="3.4"/>
      <path d="M115 15h8m-4-5v10" stroke="#223749" stroke-width="1.8"/>
      <path d="M197 13l-16 1-7-6h-4l4 11 22 1q13 2 16-3l-6-6h-7z" fill="url(#midnight-ink)"/>
      <path d="M199 12h7l4 4h-12z" fill="#b5c0b9"/>
      <path d="M201 11V6m-17 0h33m-24 14-2 4h15" fill="none" stroke="#354959" stroke-width="2"/>
      <path d="M174 17h6" stroke="#962e35" stroke-width="2.5"/>
    """),
    "road": ("warm-sky", """
      <path d="M0 40q22-20 55-7 37-21 75-3 18 6 28 3 44-24 82 0v42H0z" fill="url(#ridge)"/>
      <path d="M0 53l49-5 41 4 68-13 82 8v28H0z" fill="url(#sea)"/>
      <path d="M4 62h24m-9 7h23m136-11h44m-31 9h34" fill="none" stroke="#aebfba" stroke-width="1.6"/>
      <path d="M82 59h11v16H82zm81-12h10v21h-10z" fill="url(#midnight-ink)"/>
      <path d="M82 60h3v15h-3zm81-12h3v20h-3z" fill="#a1a99e"/>
      <path d="M0 72l200-28 40 3v6L87 75H0z" fill="url(#midnight-ink)"/>
      <path d="M0 66l200-28 40 3v6L16 74H0z" fill="url(#earth)"/>
      <path d="M0 62l200-28 40 5M36 58v-7m36 2v-7m37 1v-7m37 2v-7m34 2v-6m24 4v-5"
            fill="none" stroke="#465861" stroke-width="2.1"/>
      <path d="M0 70l83-11 9-2m53-6 14-2m18-2 13-2" fill="none" stroke="#ead6ac" stroke-width="1.7"/>
      <ellipse cx="104" cy="57" rx="75" ry="8" fill="url(#shadow)" transform="rotate(-8 104 57)"/>
      <g transform="translate(166 35) scale(.66)">
        <use href="#person" fill="#42545b"/>
        <path d="M-13-13q5-6 11-2l1 10-11 2z" fill="#e4b972"/>
      </g>
      <g transform="translate(137 34) scale(.84)">
        <use href="#person" fill="#475a55"/>
        <path d="M-12-5l12-2 2 10-12 2z" fill="#e4b972"/>
      </g>
      <g transform="translate(104 37) scale(.93)">
        <use href="#person" fill="#87414a"/>
        <path d="M-9-19q7-5 15 0l-3 7H-9z" fill="#e4b972"/>
      </g>
      <g transform="translate(68 39) scale(1.13)">
        <use href="#person" fill="#23394a"/>
        <path d="M-14-8q4-6 11-4l2 12-8 3-6-2z" fill="url(#brass)" stroke="#746256" stroke-width="1.3"/>
        <path d="M-12-6l10 4m5 0 7 5 3-1" fill="none" stroke="#344958" stroke-width="2"/>
      </g>
    """),
    "tents": ("storm-sky", """
      <path d="M0 39l43-8 26 3 36-4 28 6 30-5 37 3 40-5v46H0z" fill="#6e827f"/>
      <path d="M0 44q67-7 123-3 47-5 117-2v36H0z" fill="url(#sea)"/>
      <path d="M154 44l27-23 28 23zM8 51l30-20 30 20z" fill="#c4b8a0"/>
      <path d="M181 21l12 23h16zM38 31l13 20h17z" fill="#8e817d"/>
      <path d="M194 51l20-18 26 18z" fill="#b0a791"/>
      <ellipse cx="112" cy="62" rx="78" ry="13" fill="url(#shadow)"/>
      <path d="M55 61l43-38 38 2 36 33-43 4z" fill="url(#earth)"/>
      <path d="M55 61l43-38 29 39z" fill="#e0c8a2"/>
      <path d="M98 23l38 2 36 33-43 4z" fill="#ac907d"/>
      <path d="M98 23l29 39m-72-1 43-38 38 2" fill="none" stroke="#f2dec0" stroke-width="2"/>
      <path d="M82 62l15-23 15 23z" fill="#364c5d"/>
      <path d="M143 38l18 17-9 1-17-18z" fill="#9a454e"/>
      <path d="M0 61q28-5 58 0t60 0 60 0 62-2v16H0z" fill="url(#sea)" opacity=".88"/>
      <path d="M9 67h29m10 4h47m21-7h32m23 4h50m-13 5h21"
            fill="none" stroke="#c6d6ce" stroke-width="1.8" opacity=".69"/>
      <path d="M46 4l-9 14m22 1-9 14m29-26-9 14m34-18-9 14m32-7-9 14m27-20-9 14m26-6-9 14m35-24-9 14m27-10-9 14m35-17-9 14m9 10-9 14M24 24l-9 14m41 1-9 14m34-17-9 14m74-1-9 14m60-18-9 14"
            fill="none" stroke="#dbe2d6" stroke-width="1.8" stroke-linecap="round" opacity=".7"/>
    """),
    "convoy": ("day-sky", """
      <path d="M0 30l48-12 46 11 44-11 42 4 60-8v61H0z" fill="url(#ridge)"/>
      <path d="M0 65c76-5 95-38 240-39v49H0z" fill="url(#asphalt)"/>
      <path d="M0 69c67-5 111-36 240-39" fill="none" stroke="#d8caac" stroke-width="2.5"/>
      <path d="M121 73q57-21 119-23" fill="none" stroke="#d8caac" stroke-width="2.5" stroke-dasharray="12 8"/>
      <ellipse cx="46" cy="56" rx="43" ry="9" fill="url(#shadow)"/>
      <use href="#person" transform="translate(17 44) scale(.92)" fill="#455a60"/>
      <use href="#person" transform="translate(34 37) scale(.78)" fill="#735956"/>
      <use href="#person" transform="translate(52 37) scale(.78)" fill="#526664"/>
      <use href="#person" transform="translate(46 47) scale(1.02)" fill="#883f49"/>
      <use href="#person" transform="translate(67 42) scale(.89)" fill="#26394c"/>
      <path d="M49 43l12-7 6-12m4 15 14-6 2-7" fill="none" stroke="#26394c" stroke-width="4" stroke-linecap="round"/>
      <path d="M81 19q11-10 19-8m-4 13q10-8 21-7" fill="none" stroke="#efe1c3" stroke-width="1.8" opacity=".77"/>
      <path d="M99 8l5 2-2 4-5-1zm18 7 5 1-1 4-6-1z" fill="#6c444a"/>
      <use href="#suv" transform="translate(173 26) scale(.65)"/>
      <ellipse cx="128" cy="68" rx="67" ry="9" fill="url(#shadow)"/>
      <use href="#suv" transform="translate(83 41) scale(1.19 .97)"/>
    """),
    "race": ("day-sky", """
      <path d="M0 37l21-13h61l22 9 25-13h55l36 13h20v21H0z" fill="url(#ridge)"/>
      <path d="M0 36h240v5H0z" fill="#546f79"/>
      <path d="M37 27h45m50-3h51" fill="none" stroke="#e4d5b5" stroke-width="2.5" stroke-dasharray="3 3"/>
      <path d="M0 49l240-10v36H0z" fill="url(#asphalt)"/>
      <path d="M0 72l240-12" stroke="#ebdcc0" stroke-width="7"/>
      <path d="M0 72l240-12" stroke="#962e35" stroke-width="7" stroke-dasharray="12 9"/>
      <ellipse cx="120" cy="62" rx="88" ry="10" fill="url(#shadow)"/>
      <path d="M38 48h26V36h13l2 15 26-4 10-5 10-15h14l11 15 18 5 33 2v7l-31 5-42-1-26 4H59v-7H38z"
            fill="#19283b"/>
      <path d="M64 38h12l3 13 27-3 15-6 7-11h10l12 13 20 4 30 2-24 6-43 1-31 4H58l8-9z" fill="url(#red-enamel)"/>
      <path d="M72 52l37-5 20-6 20 3 31 5m-97 8h16" fill="none" stroke="#edb591" stroke-width="2.8"/>
      <path d="M127 35l3-8h10l5 9z" fill="#e4b972"/>
      <path d="M184 52h20v7h-24zM38 37h35v5H38z" fill="#19283b"/>
      <ellipse cx="77" cy="59" rx="11" ry="12" fill="#19283b"/>
      <ellipse cx="163" cy="57" rx="10" ry="10.5" fill="#19283b"/>
      <ellipse cx="77" cy="59" rx="4" ry="4.8" fill="#8f9c9e"/>
      <ellipse cx="163" cy="57" rx="3.8" ry="4.4" fill="#8f9c9e"/>
      <path d="M191 43l-6-36" stroke="#26394c" stroke-width="2.6"/>
      <path d="M185 7q10-5 20-2t20-1l3 21q-10 4-20 1t-20 2z" fill="#f1e4c9"/>
      <path d="M185 7q5-3 10-2l1 7q-5 0-10 2zm20-2q5 2 10 1l1 7q-5 1-10-1zm-9 7q5 0 10 0l1 7q-5-2-10 0zm20 1q5 0 10-2l1 7q-5 2-10 2zm-29 8q5-2 10-2l1 7q-5 0-10 2zm20-2q5 2 10 1l1 7q-5 1-10-1z"
            fill="#26394c"/>
    """),
    "beirut_protest": ("day-sky", """
      <path d="M0 53V33h18V23h20v14h19V26h14v20h20V28h23v9h20v-8h17v14h28V27h14v-7h17v21h14v-7h16v41H0z"
            fill="#819591"/>
      <path d="M0 62q112-15 240-16v29H0z" fill="url(#asphalt)"/>
      <path d="M146 68l19-1m12-2 19-1m12-1 20-2" fill="none" stroke="#e4d2ad" stroke-width="2.5"/>
      <path d="M160 56V29m65 24V26" fill="none" stroke="#40545c" stroke-width="4"/>
      <rect x="151" y="9" width="82" height="28" rx="3" fill="#3d6864" stroke="#e9e1c6" stroke-width="2"/>
      <path d="M-2-5q0-6 2-6t2 6v3l11 5v3L2 3v4l4 3v2l-6-2-6 2v-2l4-3V3l-11 3V3l11-5z"
            fill="#f1e4c9" transform="translate(184 23) rotate(28)"/>
      <path d="M210 29l11-13m-9 0h9v10" fill="none" stroke="#f1e4c9" stroke-width="2.8" stroke-linejoin="round"/>
      <ellipse cx="76" cy="72" rx="75" ry="12" fill="url(#shadow)"/>
      <use href="#person" transform="translate(21 58) scale(.84)" fill="#607777"/>
      <use href="#person" transform="translate(48 55) scale(.83)" fill="#6e595b"/>
      <use href="#person" transform="translate(80 52) scale(.78)" fill="#506471"/>
      <use href="#person" transform="translate(121 55) scale(.85)" fill="#546968"/>
      <use href="#person" transform="translate(140 58) scale(.94)" fill="#5f5c64"/>
      <path d="M52 60L43 12m51 46 7-53" fill="none" stroke="#23394a" stroke-width="2.6"/>
      <path d="M43 12q18-7 42-1v24q-21-6-38 1zm58-7q16 7 35 3v24q-20 4-38-3z" fill="#f5e5c7"/>
      <path d="M43 12q18-7 42-1v6q-23-6-41 1zm3 18q17-7 39-1v6q-22-6-38 1z
               M101 5q16 7 35 3v6q-20 4-36-3zm-2 18q17 7 37 3v6q-20 4-38-3z" fill="#a3454b"/>
      <path d="M64 17l-7 10h14zm53-3-7 10h14z" fill="#436b60"/>
      <use href="#person" transform="translate(31 65) scale(1.05)" fill="#344859"/>
      <use href="#person" transform="translate(55 67) scale(1.2)" fill="#223749"/>
      <use href="#person" transform="translate(76 69) scale(1.19)" fill="#7f4148"/>
      <use href="#person" transform="translate(99 64) scale(1.1)" fill="#26394c"/>
      <use href="#person" transform="translate(124 70) scale(1.19)" fill="#344859"/>
      <path d="M53 55l-3-12m48 11 1-13" stroke="#223749" stroke-width="4.4" stroke-linecap="round"/>
    """),
}


def illustration(name, x, y, width, height):
    sky, artwork = SCENES[name]
    return (
        f'<svg x="{x}" y="{y}" width="{width}" height="{height}" '
        f'viewBox="0 0 240 75" preserveAspectRatio="none">'
        f'<rect width="240" height="75" fill="url(#{sky})"/>{artwork}</svg>'
    )
