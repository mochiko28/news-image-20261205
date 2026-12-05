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
      <path d="M71 63l45-19 124 9v22h-42l-89-8-19 8H60z" fill="url(#midnight-ink)"/>
      <path d="M71 63l45-19 124 9v6l-124-9-45 19z" fill="#c9d4cd"/>
      <path d="M123 51l-8 16m26-15-7 17m26-16-7 18m26-17-6 19m25-17-6 17m24-16-5 17m24-16-5 17"
            fill="none" stroke="#a9b9ba" stroke-width="4.5"/>
      <path d="M117 67l-9 8m27-7-7 7m25-5-4 5m25-3-2 3m20-2-1 2"
            stroke="#e1e5d7" stroke-width="4" stroke-linecap="round"/>
      <path d="M24 6Q62 10 114 29l-16-3Q55 12 24 6zm87 6q40 8 68 25l-13-4q-27-13-55-21z"
            fill="url(#ember-trail)"/>
      <path d="M111 28l9 5-3 2-10-4-5-6zm65 7 10 7-3 2-10-5-4-7z"
            fill="#ffe3a8" stroke="#a75048" stroke-width="1.3"/>
      <g fill="#c3cccb" stroke="#151e30" stroke-width="1.4">
        <use href="#uav-silhouette" transform="translate(56 21) rotate(8) scale(1.3)"/>
        <use href="#uav-silhouette" transform="translate(136 23) rotate(8) scale(.9)"/>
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
      <use href="#drum" transform="translate(42 43) scale(1.03 .91)" color="#98424a"/>
      <use href="#drum" transform="translate(143 42) scale(1.09 .94)" color="#4b687d"/>
      <use href="#drum" transform="translate(91 44) scale(1.15 .94)" color="#4d7368"/>
      <path d="M77 0h32l-6 12-3 12-11 8q-5 3-8-1l7-9-11 5q-5 2-6-3l9-12z" fill="#6d494b"/>
      <path d="M77 0h24l-8 14-12 7-7 6-3-3 9-12z" fill="#ac7562"/>
      <path d="M88 0h21l-5 11-22-2z" fill="url(#red-enamel)"/>
      <circle cx="91" cy="35" r="6.3" fill="url(#marble)" stroke="#76544f" stroke-width="1.3"/>
      <path d="M91 41v2" fill="none" stroke="#f5e5c3" stroke-width="1.8" stroke-linecap="round"/>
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
      <path d="M220 15q-60-1-99 16l19-3q36-11 80-13z" fill="url(#incoming-trail)"/>
      <path d="M73 59q20-20 46-27" fill="none" stroke="#c0d2cc" stroke-width="3.1"/>
      <path d="M149 22l-7 7-16 4-2-3 13-8z" fill="#f6dfac"/>
      <ellipse cx="119" cy="32" rx="33" ry="25" fill="url(#burst-glow)"/>
      <path d="M117 16l5 10 14-5-9 9 13 5-15 1 3 11-10-9-11 7 5-10-12-4 13-2z" fill="#fff1cc"/>
      <path d="M104 20l5 4m21 16 8 4m-20 0 1 9m22-25 10-2"
            fill="none" stroke="#efb582" stroke-width="2.3" stroke-linecap="round"/>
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
    "tunnel": ("storm-sky", """
      <path d="M0 38L29 17 53 20 75 7 103 9 135 17 152 28 184 32 212 27 240 34V75H0Z"
            fill="url(#ridge)"/>
      <path d="M0 53l31-14 18 3 17-15 11 8-13 34H0zm159-11 19-9 27 6 35-3v33h-77z"
            fill="#435958"/>
      <path d="M51 64V49a58 34 0 0 1 116 0v15Z" fill="url(#metal)" stroke="#b4b8aa" stroke-width="2"/>
      <path d="M63 64V49a46 25 0 0 1 92 0v15Z" fill="#182336"/>
      <path d="M71 57v-8a38 19 0 0 1 76 0v8" fill="none" stroke="#4b5761" stroke-width="2"/>
      <path d="M82 51h5m43 0h6" stroke="#efc485" stroke-width="2.2" stroke-linecap="round"/>
      <path d="M64 60h92l58 15H28Z" fill="url(#asphalt)"/>
      <path d="M63 61 32 75m124-14 49 14m-105-13-1 4m-2 4-2 5"
            fill="none" stroke="#dfd6bc" stroke-width="1.7"/>
      <ellipse cx="109" cy="42" rx="41" ry="21" fill="url(#burst-glow)" opacity=".64"/>
      <path d="M91 45c-9-4-10-9-5-14-13 1-23-4-22-12-16 4-34-1-38-9 12 0 16-7 29-5 7-6 20-7 31-2 13-3 31 1 34 12 12 0 21 7 15 14 12 4 11 13 2 17Z"
            fill="url(#smoke)"/>
      <path d="M44 13c11 4 22-4 31-1m-5 11c11 3 24-5 35 0m-13 9c8 1 17-4 25 0"
            fill="none" stroke="#c6c4b0" stroke-opacity=".56" stroke-width="2.5" stroke-linecap="round"/>
      <ellipse cx="141" cy="66" rx="59" ry="8" fill="url(#shadow)"/>
      <path d="M89 45l62-2v17l-62 2Z" fill="#d9b692" stroke="#573d47" stroke-width="2"/>
      <path d="M94 48l54-2m-54 5 37-1" fill="none" stroke="#f0d3ad" stroke-width="1.6"/>
      <path d="M88 59h67v5H88z" fill="#532f3d"/>
      <path d="M151 50h15l11 6v8h-26z" fill="url(#red-enamel)" stroke="#532f3d" stroke-width="1.6"/>
      <path d="M156 52h9l7 4h-16z" fill="#d2e0da"/>
      <path d="M173 61h4" stroke="#f7d38d" stroke-width="2.6"/>
      <path d="M101 65h10m22 0h10m15 0h10" stroke="#182336" stroke-width="6" stroke-linecap="round"/>
      <path d="M104 65h1m31 0h1m24 0h1" stroke="#9ba6a4" stroke-width="2.3" stroke-linecap="round"/>
    """),
    "bitcoin": ("warm-sky", """
      <path d="M0 0h240v75H0z" fill="#e8dfc9" opacity=".47"/>
      <path d="M0 15h240M0 32h240M0 49h240M0 66h240M31 0v75m35-75v75m35-75v75m35-75v75m35-75v75m35-75v75"
            fill="none" stroke="#758584" stroke-opacity=".33" stroke-width="1.1"/>
      <path d="M18 22l43 6 26-5 33 16 20-6 25 14 21-4 34 19v13H18z"
            fill="url(#red-enamel)" opacity=".18"/>
      <path d="M18 22l43 6 26-5 33 16 20-6 25 14 21-4 34 19m-19 0h19l-7-15"
            fill="none" stroke="#962e35" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>
      <g transform="translate(-57 6)">
        <ellipse cx="143" cy="62" rx="40" ry="10" fill="url(#shadow)"/>
        <circle cx="147" cy="33" r="27" fill="#846049"/>
        <circle cx="141" cy="32" r="27" fill="url(#brass)" stroke="#f2d39e" stroke-width="2"/>
        <circle cx="141" cy="32" r="22" fill="none" stroke="#9a684b" stroke-width="1.7"/>
        <path d="M131 21h12c11 0 11 12 0 12h-9m9 0c13 0 12 12 1 12h-13m4-24v24m4-30v6m6-6v6m-6 24v6m6-6v6"
              fill="none" stroke="#593945" stroke-width="3.7" stroke-linecap="round"/>
      </g>
    """),
    "podium": ("night-sky", """
      <path d="M0 0h240v64H0Z" fill="#243550"/>
      <ellipse cx="120" cy="41" rx="105" ry="48" fill="url(#sky-glow)" opacity=".69"/>
      <path d="M0 0h29l9 64H0Zm240 0h-29l-9 64h38Z" fill="#71364d"/>
      <path d="M14 0l6 64m206-64-6 64" stroke="#a45f69" stroke-width="2"/>
      <path d="M0 64h240v11H0Z" fill="#253044"/>
      <path d="M0 64h240" stroke="#b29372" stroke-width="1.5"/>
      <ellipse cx="121" cy="70" rx="71" ry="6" fill="url(#shadow)"/>
      <path d="M43 17v50m140-44v44" stroke="#e2bd84" stroke-width="2.4" stroke-linecap="round"/>
      <path d="M44 20h42v24H44Z" fill="#8d3552"/>
      <path d="M44 20h12l7 3-7 3 7 3-7 3 7 3-7 3 7 3-7 3H44Z" fill="#f8eedc"/>
      <path d="M184 26h42v24h-42Z" fill="#334c75"/>
      <path d="M184 26l42 24m0-24-42 24" stroke="#eee8d9" stroke-width="4"/>
      <path d="M184 26l42 24m0-24-42 24" stroke="#ae4d56" stroke-width="1.35"/>
      <path d="M205 26v24m-21-12h42" stroke="#eee8d9" stroke-width="7"/>
      <path d="M205 26v24m-21-12h42" stroke="#ae4d56" stroke-width="3.6"/>
      <g transform="translate(13 0)">
        <path d="M105 45l-2-13 5-7m27 20 2-13-5-7" fill="none" stroke="#182336" stroke-width="2.7"/>
        <path d="M106 27l5-5m23 5-5-5" stroke="#182336" stroke-width="4.5" stroke-linecap="round"/>
        <path d="M91 48h59l-8 24H99Z" fill="url(#red-enamel)" stroke="#502d3e" stroke-width="2"/>
        <path d="M88 44h65v6H88Z" fill="#f3deba"/>
        <path d="M106 55h29v11h-29Z" fill="#f0d4a8"/>
        <path d="M120 57l4 3-4 3-4-3Z" fill="#8d3552"/>
        <path d="M94 71h53v4H94Z" fill="#452c3e"/>
      </g>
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
    "water_cannon": ("day-sky", """
      <path d="M0 35q55 3 114-1t126 0v41H0z" fill="url(#sea)"/>
      <path d="M0 48h20m161-6h34M11 56h32m146 13h36" fill="none" stroke="#c8ddd3" stroke-width="2"/>
      <path d="M0 39h71l-13 12H8z" fill="#344d61"/>
      <path d="M12 32h36v8H12zm9-6h19v6H21z" fill="#d7ddd2"/>
      <path d="M32 26V14m-7 7h15" fill="none" stroke="#40586a" stroke-width="2"/>
      <path d="M89 52h144l-20 14H110z" fill="#203e55"/>
      <path d="M89 48h144l-7 9H100z" fill="#e7e5d6"/>
      <path d="M135 48V35h14V26h52l13 22z" fill="#dce0d4"/>
      <path d="M153 28h47l5 8h-52z" fill="#375468"/>
      <path d="M175 26V13m-10 4h17" fill="none" stroke="#394f62" stroke-width="2.5"/>
      <path d="M183 17h13v7h-13z" fill="#964048"/>
      <path d="M183 17h13v3h-13z" fill="#466c8b"/>
      <path d="M183 17l5 4-5 3z" fill="#fbf1d8"/>
      <path d="M215 48l-10 9h-6l10-9z" fill="#b44048"/>
      <path d="M38 32q56-20 99 14M41 31q48-19 89 11"
            fill="none" stroke="#f6f7e8" stroke-width="3.4" stroke-linecap="round"/>
      <path d="M132 53q-15-2-16-10 7 2 14 1-7-10 0-12l7 10 9-5-2 10 8 1-10 7z" fill="#f6f7e8"/>
      <path d="M118 49l-7-2m27-11 3-5m9 14 8-3M103 63q18 9 47 6m33 2 28-4 18-9"
            fill="none" stroke="#d9ebe4" stroke-width="2.4" stroke-linecap="round"/>
    """),
    "guayaquil": ("storm-sky", """
      <path d="M0 41h240v34H0z" fill="url(#sea)"/>
      <path d="M0 48V31h21v-5h30v23zm57 0V24h19v-7h25v32zm114 4V26h25v-9h28v35zm57 1V32h12v21z"
            fill="#667e82"/>
      <path d="M20 54V36l29-17 33 16v19z" fill="#d09c75"/>
      <path d="M14 37l35-22 40 22-11 2-29-15-28 17z" fill="#764d50"/>
      <path d="M103 57V39l27-19 31 17v20z" fill="#d4b48c"/>
      <path d="M99 39l30-22 39 21-11 3-28-15-24 16z" fill="#4d6270"/>
      <path d="M32 41h11v10H32zm24 0h11v10H56zm57 1h10v12h-10zm25 0h11v12h-11z" fill="#3c5261"/>
      <path d="M0 50q30 3 52 2t47 2q39 6 70-1t71 0v22H0z" fill="url(#sea)"/>
      <path d="M104 66h82l-11 8h-62z" fill="#754951"/>
      <path d="M113 66l16-9h27l14 9z" fill="#c0d2ce" stroke="#344f61" stroke-width="2"/>
      <path d="M142 58v8m-16-5-8 6m39-7 8 7" stroke="#344f61" stroke-width="2"/>
      <path d="M1 57h31m18 5h40m83-4h43m-23 10h41m-33 5h25m-139-4h18"
            stroke="#c3dcda" stroke-width="2.2" fill="none" stroke-linecap="round"/>
      <path d="M31 4l-7 11m26-8-7 11m31-12-7 11m27-1-7 11m28-16-7 11m32-8-7 11m27-8-7 11
               M7 34 0 45m98-13-7 11m94-11-7 11m26-10-7 11m32-10-7 11"
            stroke="#d3e3e0" stroke-width="1.7" fill="none" stroke-linecap="round"/>
    """),
}


def illustration(name, x, y, width, height):
    sky, artwork = SCENES[name]
    return (
        f'<svg x="{x}" y="{y}" width="{width}" height="{height}" '
        f'viewBox="0 0 240 75" preserveAspectRatio="none">'
        f'<rect width="240" height="75" fill="url(#{sky})"/>{artwork}</svg>'
    )
