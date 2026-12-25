def build_front_matter(uni_logo_uri: str, brand_logo_uri: str) -> str:
    return f"""
<!-- ==================== COVER PAGE ==================== -->
<div class="cover-page">
  <div>
    <div class="cover-header">
      <div class="cover-header-left">
        <img class="cover-logo-uni" src="{uni_logo_uri}" alt="Sphinx University Logo" />
        <div class="cover-uni-text">
          <h3>SPHINX UNIVERSITY</h3>
          <p>Faculty of Computers and Artificial Intelligence</p>
        </div>
      </div>
      <img class="cover-logo-brand" src="{brand_logo_uri}" alt="New Assiut Flow Digital Twin" />
    </div>

    <div class="cover-center">
      <div class="cover-badge">Graduation Project Documentation &bull; Academic Year 2025&ndash;2026</div>
      <h1 class="cover-title">New Assiut City Water Distribution Network</h1>
      <div class="cover-subtitle">
        Hydraulic&ndash;Stochastic Digital Twin, Multi-Agent Emergency Operations &amp; Interactive 3D/2D Web Analytics Platform (v27)
      </div>
      <div class="cover-divider"></div>
      <div class="cover-doc-type">Technical System Documentation &amp; Engineering Report</div>
      <p class="cover-faculty">
        Submitted in Partial Fulfillment of the Requirements for the Bachelor's Degree<br/>
        <strong>Faculty of Computers and Artificial Intelligence (Computers &amp; AI) &mdash; Sphinx University</strong>
      </p>
    </div>

    <div class="cover-kpi-strip">
      <div class="cover-kpi">
        <div class="val">85,344</div>
        <div class="lbl">Residents Served (61 Areas)</div>
      </div>
      <div class="cover-kpi">
        <div class="val">405 L/s</div>
        <div class="lbl">Treatment Plant Capacity</div>
      </div>
      <div class="cover-kpi">
        <div class="val">14,000 m&sup3;</div>
        <div class="lbl">Active Daily-Cycling Storage</div>
      </div>
      <div class="cover-kpi">
        <div class="val">99.986%</div>
        <div class="lbl">Volumetric Reliability (Agents ON)</div>
      </div>
    </div>

    <div class="cover-meta-grid">
      <div class="cover-meta-box">
        <h4>Prepared By (11 Members)</h4>
        <ul class="team-list" style="font-size: 8.4pt;">
          <li class="team-leader"><span>1. Ahmed Shaban Abdalla Mahfouz <em>(Team Leader)</em></span><span>42510215</span></li>
          <li><span>2. Menaa Allah Ashraf Mostafa Ahmed</span><span>42510188</span></li>
          <li><span>3. Kermina Ashraf Said</span><span>42510313</span></li>
          <li><span>4. Youssef Hassan Mohamed</span><span>42510234</span></li>
          <li><span>5. Mohammed Raafat Abd El-Sabour</span><span>42510057</span></li>
          <li><span>6. Menna Samir Mohamed</span><span>42510387</span></li>
          <li><span>7. Mohamed Saad Allam</span><span>42510239</span></li>
          <li><span>8. Mariam Ali Abd El-Moaz</span><span>42510226</span></li>
          <li><span>9. Farida Mohammed Abdelrahm</span><span>42510231</span></li>
          <li><span>10. Mohamed Mahmoud Mohamed Abdelgaber</span><span>42510216</span></li>
          <li><span>11. Mariam Emad El Dein Haridy</span><span>42510194</span></li>
        </ul>
      </div>
      <div class="cover-meta-box">
        <h4>Academic Supervision</h4>
        <p style="margin: 6px 0 2px 0; font-size: 11pt; font-weight: 800; color: #1B365D;">Dr. Amr A. Hassanain</p>
        <p style="margin: 0 0 10px 0; font-size: 8.8pt; color: #475569;">Academic Supervisor &mdash; New Assiut Water Digital Twin Project</p>
        <h4 style="margin-top: 10px;">Live Platform &amp; Repository</h4>
        <p style="margin: 4px 0 0 0; font-size: 8.2pt; color: #0E7490; word-break: break-all;">
          <strong>Web Twin:</strong> https://ahmedshaban0.github.io/new-assiut-water-sim/<br/>
          <strong>GitHub:</strong> https://github.com/AhmedShaban0/new-assiut-water-sim<br/>
          <strong>Design Baseline:</strong> <code>design/design_v27-final.json</code>
        </p>
      </div>
    </div>
  </div>

  <div class="cover-footer">
    Sphinx University &bull; New Assiut City, Egypt &bull; Faculty of Computers and Artificial Intelligence &bull; 2025&ndash;2026
  </div>
</div>

<!-- ==================== ACKNOWLEDGEMENT ==================== -->
<div class="chapter-break">
  <h1 class="chapter-title"><span class="ch-num"></span>Acknowledgement</h1>
  <p>
    First and foremost, we express our deepest gratitude to our academic supervisor, <strong>Dr. Amr A. Hassanain</strong>,
    for his continuous guidance, critical engineering review, and unwavering support throughout every stage of the
    <em>New Assiut City Water Distribution Network Digital Twin</em> project. His insistence on mathematical rigor,
    data provenance transparency, and honest physical validation shaped this work from an initial schematic model into a
    reproducible hydraulic&ndash;stochastic engineering platform.
  </p>
  <p>
    We extend our sincere appreciation to the faculty members, teaching assistants, and administration of the
    <strong>Faculty of Computers and Artificial Intelligence at Sphinx University</strong> for providing an inspiring
    academic environment that encourages applying computational modeling, discrete-event simulation, artificial intelligence,
    and 3D geospatial visualization to real-world Egyptian urban infrastructure challenges.
  </p>
  <p>
    We also acknowledge the open-source engineering communities behind <strong>WNTR / EPANET 2.2</strong>,
    <strong>SimPy</strong>, <strong>MapLibre GL JS</strong>, <strong>Three.js</strong>, and <strong>React</strong>, as well
    as the public geospatial initiatives (Copernicus Sentinel-2, Microsoft Global ML Building Footprints, and OpenStreetMap)
    whose open tools and datasets made high-resolution modeling of New Assiut City possible.
  </p>
  <p>
    Finally, we thank our families and colleagues for their patience, encouragement, and support throughout our academic
    journey at Sphinx University.
  </p>
  <div style="margin-top: 22px; text-align: right; font-size: 9.8pt;">
    <strong>Ahmed Shaban Abdalla Mahfouz</strong> (ID: 42510215) &mdash; <em>Team Leader</em><br/>
    <span style="color: #64748B;">Faculty of Computers and Artificial Intelligence, Sphinx University</span>
  </div>
</div>

<!-- ==================== ABSTRACT ==================== -->
<div class="chapter-break">
  <h1 class="chapter-title"><span class="ch-num"></span>Abstract</h1>
  <p>
    Reliable potable water distribution is a foundational challenge for rapidly expanding new urban communities in Upper
    Egypt. <strong>New Assiut City</strong>, situated on the eastern desert plateau of Assiut Governorate, serves
    <strong>85,344 residents</strong> across <strong>61 official residential and institutional service areas</strong>
    with a mean daily demand of <strong>221.28 L/s</strong> (19,118.6 m&sup3;/day) and a peak hourly demand of
    <strong>517.77 L/s</strong>, supplied through a single 22 km DN800 raw-water main from the Nile to a
    <strong>405 L/s (35,000 m&sup3;/day)</strong> treatment plant. Because peak demand already exceeds continuous plant
    output, city-wide water security depends critically on active storage cycling, pressure-zone regulation, pump
    redundancy, and rapid emergency response during main breaks or power outages.
  </p>
  <p>
    This graduation project presents an end-to-end <strong>Hydraulic&ndash;Stochastic Digital Twin (v27)</strong> for the
    New Assiut City water distribution network. All engineering, simulation, and web-visualization layers read from a single
    authoritative design source of truth (<code>design/design_v27-final.json</code>) covering 61 official areas,
    11 physical feeders (<code>FEED-01</code>&ndash;<code>FEED-11</code>), 3 pressure zones (HGL 124 / 136 / 148 m),
    5 N+1 pump stations, 5 continuously modulating pressure-reducing valves (PRVs), and 7 storage tanks
    (15,750 m&sup3; installed; 14,000 m&sup3; active daily-cycling).
  </p>
  <p>
    The computational core couples two complementary engines: (1) a <strong>WNTR / EPANET 2.2 Pressure-Driven Demand (PDD)</strong>
    hydraulic solver modeling all 61 junctions under Hazen&ndash;Williams hydraulics (<em>C</em> = 130), and (2) a
    <strong>SimPy discrete-event Monte Carlo engine</strong> using independent deterministic SHA-256 random streams, a
    720-hour warm-up excluded from 8,760-hour annual statistics, and elevation-aware supply allocation with exact mass
    conservation (<code>err &lt; 10<sup>&minus;9</sup> m&sup3;</code>). An integrated <strong>behavioural agent layer</strong>
    models household rooftop storage tanks (65% adoption, 4 h buffer, +35% post-outage refill surge), a 4-truck emergency
    water tanker fleet (20 m&sup3; each), and Haversine-routed repair crews (<code>M/M/c</code> queueing).
  </p>
  <p>
    Across 30 Monte Carlo replications, baseline annual shortage averages <strong>11.50 &plusmn; 9.71 h/yr</strong>
    (<strong>2,001.1 m&sup3;/yr</strong> unserved; <strong>99.971%</strong> volumetric reliability). True paired attribution
    proves that pipe breaks contribute <strong>+7.23 &plusmn; 1.57 h/yr</strong>, plant outages contribute
    <strong>+4.23 &plusmn; 1.14 h/yr</strong>, and single pump failures contribute <strong>0.00 &plusmn; 0.00 h/yr</strong>
    thanks to N+1 redundancy. Activating smart hysteresis/demand-aware tank control cuts <code>T-RH</code> inlet valve
    chatter by <strong>40.5%</strong> (1,821.9 &rarr; 1,084.1 cycles/yr) and activates the 2,000 m&sup3; <code>T-Z1</code>
    peak-shaving tank. Enabling the agent layer slashes unserved volume by <strong>50.4%</strong> (to <strong>992.3 m&sup3;/yr</strong>,
    <strong>99.986%</strong> reliability). Stress experiments (A&ndash;J) expose a severe <strong>population capacity cliff
    between 110,000 and 135,000 residents</strong> (38.0 &rarr; 1,139.3 h/yr), refuting legacy 175,000-resident growth
    claims. Formal verification passes <strong>13 of 14 checks</strong>, honestly flagging a single minimum-pressure
    shortfall at <code>AREA-14</code> (1.44 bar vs. 1.50 bar floor). Finally, all results are delivered through an
    interactive <strong>3D/2D Web Digital Twin</strong> (React 19, MapLibre GL JS, Three.js, and an in-browser TypeScript
    simulation port) deployed live on GitHub Pages.
  </p>
</div>

<!-- ==================== TABLE OF CONTENTS ==================== -->
<div class="chapter-break">
  <h1 class="chapter-title"><span class="ch-num"></span>Table of Contents</h1>
  <ul class="toc-list">
    <li class="toc-item toc-ch"><span>Front Matter &mdash; Acknowledgement, Abstract, List of Figures &amp; Tables</span><span class="toc-tag">Front</span></li>
    <li class="toc-item toc-ch"><span>Chapter 1: Introduction &amp; Project Proposal</span><span class="toc-tag">Ch. 1</span></li>
    <li class="toc-item toc-sub"><span>1.1 Project Title &amp; Context &bull; 1.2 Background &bull; 1.3 Problem Statement &bull; 1.4 Project Objectives</span><span class="toc-tag">1.1&ndash;1.4</span></li>
    <li class="toc-item toc-sub"><span>1.5 Project Scope &bull; 1.6 Expected Outcomes &bull; 1.7 Tools &amp; Technology Stack &bull; 1.8 Deliverables</span><span class="toc-tag">1.5&ndash;1.8</span></li>
    <li class="toc-item toc-ch"><span>Chapter 2: Software Analysis, Feasibility &amp; Stakeholder Study</span><span class="toc-tag">Ch. 2</span></li>
    <li class="toc-item toc-sub"><span>2.1 Problem Analysis &amp; Target User Groups &bull; 2.2 Definitions &amp; Acronyms &bull; 2.3 Related Work</span><span class="toc-tag">2.1&ndash;2.3</span></li>
    <li class="toc-item toc-sub"><span>2.4 Business Value &amp; Feasibility Study (Technical, Economic, Organizational) &bull; 2.5 Use Cases</span><span class="toc-tag">2.4&ndash;2.5</span></li>
    <li class="toc-item toc-sub"><span>2.6 Functional &amp; Non-Functional Requirements &bull; 2.7 Stakeholder Analysis &amp; Power-Interest Matrix</span><span class="toc-tag">2.6&ndash;2.7</span></li>
    <li class="toc-item toc-ch"><span>Chapter 3: Physical Network Design &amp; Data Architecture</span><span class="toc-tag">Ch. 3</span></li>
    <li class="toc-item toc-sub"><span>3.1 Single Source of Truth (design_v27-final.json) &bull; 3.2 61 Official Service Areas &amp; 3 Pressure Zones</span><span class="toc-tag">3.1&ndash;3.2</span></li>
    <li class="toc-item toc-sub"><span>3.3 Storage Tanks, Pump Stations (N+1), PRVs &amp; Standby Generation &bull; 3.4 Pipe &amp; Feeder Schedule</span><span class="toc-tag">3.3&ndash;3.4</span></li>
    <li class="toc-item toc-sub"><span>3.5 Geographic Network Maps &bull; 3.6 Data Dictionary &bull; 3.7 Master Assumptions &amp; Data Provenance</span><span class="toc-tag">3.5&ndash;3.7</span></li>
    <li class="toc-item toc-ch"><span>Chapter 4: Hydraulic, Stochastic &amp; Multi-Agent Simulation Methodology</span><span class="toc-tag">Ch. 4</span></li>
    <li class="toc-item toc-sub"><span>4.1 End-to-End System Architecture &bull; 4.2 Mathematical Formulation &amp; Governing Equations</span><span class="toc-tag">4.1&ndash;4.2</span></li>
    <li class="toc-item toc-sub"><span>4.3 WNTR / EPANET 2.2 PDD Hydraulic Model &bull; 4.4 SimPy Monte Carlo &amp; SHA-256 RNG Streams</span><span class="toc-tag">4.3&ndash;4.4</span></li>
    <li class="toc-item toc-sub"><span>4.5 Behavioural Agent Layer (Rooftop Tanks, Tankers, M/M/c Crews) &bull; 4.6 Smart Control Policies</span><span class="toc-tag">4.5&ndash;4.6</span></li>
    <li class="toc-item toc-ch"><span>Chapter 5: Experimental Results, Case Study &amp; Formal Validation</span><span class="toc-tag">Ch. 5</span></li>
    <li class="toc-item toc-sub"><span>5.1 30-Replication Baseline &amp; Paired Attribution &bull; 5.2 Smart Control &amp; Crew/Tanker Benchmarks</span><span class="toc-tag">5.1&ndash;5.2</span></li>
    <li class="toc-item toc-sub"><span>5.3 Structured Experiments A&ndash;J (95% CIs) &amp; Population Capacity Cliff (110k&ndash;135k)</span><span class="toc-tag">5.3</span></li>
    <li class="toc-item toc-sub"><span>5.4 Real-World Case Study: 13 December 500 mm Main Break Replay (5 h &amp; 12 h)</span><span class="toc-tag">5.4</span></li>
    <li class="toc-item toc-sub"><span>5.5 Most Vulnerable Service Areas &bull; 5.6 Formal Verification &amp; Validation (13/14 PASS, 1 Honest FAIL)</span><span class="toc-tag">5.5&ndash;5.6</span></li>
    <li class="toc-item toc-ch"><span>Chapter 6: Interactive 3D/2D Web Digital Twin &amp; UI/UX Design</span><span class="toc-tag">Ch. 6</span></li>
    <li class="toc-item toc-sub"><span>6.1 Dual-Engine Architecture (Python SimPy vs. In-Browser TypeScript Port) &bull; 6.2 Visual Design System</span><span class="toc-tag">6.1&ndash;6.2</span></li>
    <li class="toc-item toc-sub"><span>6.3 Live Interface Walkthrough (Landing, 3D GIS Twin, Analytics Overlay, 10-Section Dashboard, 13 Dec)</span><span class="toc-tag">6.3</span></li>
    <li class="toc-item toc-sub"><span>6.4 Automated Testing (34 Unit Tests) &amp; GitHub Pages CI/CD Pipeline</span><span class="toc-tag">6.4</span></li>
    <li class="toc-item toc-ch"><span>Chapter 7: Project Planning, Management &amp; Risk Assessment</span><span class="toc-tag">Ch. 7</span></li>
    <li class="toc-item toc-sub"><span>7.1 Engineering Methodology &bull; 7.2 Work Breakdown Structure (WBS) &bull; 7.3 Project Timeline (Gantt)</span><span class="toc-tag">7.1&ndash;7.3</span></li>
    <li class="toc-item toc-sub"><span>7.4 Before/After Reconciliation (Phase 0 vs. Phase 11) &bull; 7.5 Risk Register &amp; Mitigation Plan</span><span class="toc-tag">7.4&ndash;7.5</span></li>
    <li class="toc-item toc-ch"><span>Chapter 8: Software Requirements Specification (IEEE 830 SRS)</span><span class="toc-tag">Ch. 8</span></li>
    <li class="toc-item toc-sub"><span>8.1 Product Perspective &amp; Operating Environment &bull; 8.2 External Interfaces &bull; 8.3 Quality Attributes &amp; Rules</span><span class="toc-tag">8.1&ndash;8.3</span></li>
    <li class="toc-item toc-ch"><span>Chapter 9: Conclusion, Quantified Recommendations &amp; Future Work</span><span class="toc-tag">Ch. 9</span></li>
    <li class="toc-item toc-sub"><span>9.1 Conclusion &bull; 9.2 Short-Term &amp; Long-Term Recommendations &bull; 9.3 Limitations &amp; Field Validation</span><span class="toc-tag">9.1&ndash;9.3</span></li>
    <li class="toc-item toc-ch"><span>References &amp; Appendices (Core Python/TypeScript/EPANET Code Snippets)</span><span class="toc-tag">App.</span></li>
  </ul>

  <h2 style="margin-top: 14px;">List of Key Figures</h2>
  <table style="font-size: 8.3pt;">
    <thead><tr><th style="width:14%;">Figure</th><th style="width:54%;">Title</th><th style="width:32%;">Source / Layer</th></tr></thead>
    <tbody>
      <tr><td><strong>Fig. 2-1</strong></td><td>System Use Case Diagram</td><td>Vector SVG (Chapter 2)</td></tr>
      <tr><td><strong>Fig. 3-1</strong></td><td>Geographic Overview: Nile Intake, 22 km Raw Main &amp; City Network</td><td><code>maps/network_with_nile.png</code></td></tr>
      <tr><td><strong>Fig. 3-2</strong></td><td>New Assiut City Distribution Network Detail (11 Feeders, 7 Tanks, 5 PRVs)</td><td><code>maps/network_city_detail.png</code></td></tr>
      <tr><td><strong>Fig. 3-3</strong></td><td>Three-Zone Hydraulic Elevation &amp; Storage Schematic</td><td>Vector SVG (Chapter 3)</td></tr>
      <tr><td><strong>Fig. 4-1</strong></td><td>End-to-End Hydraulic&ndash;Stochastic Digital Twin Architecture</td><td>Vector SVG (Chapter 4)</td></tr>
      <tr><td><strong>Fig. 5-1 &ndash; 5-8</strong></td><td>Monte Carlo, Warm-Up, Sensitivity Cliff, 95% CI &amp; Hysteresis Plots</td><td><code>simulation/figures/fig1..7</code></td></tr>
      <tr><td><strong>Fig. 6-1 &ndash; 6-5</strong></td><td>Live 3D/2D Web Digital Twin &amp; 10-Section Engineering Dashboard</td><td>Live App Captures (1440&times;900 @2x)</td></tr>
    </tbody>
  </table>
</div>
"""


def build_chapter_1() -> str:
    return """
<!-- ==================== CHAPTER 1 ==================== -->
<div class="chapter-break">
  <h1 class="chapter-title"><span class="ch-num">1</span>Introduction &amp; Project Proposal</h1>
  <p>
    This chapter introduces the graduation project developed at the <strong>Faculty of Computers and Artificial Intelligence,
    Sphinx University</strong>, under the supervision of <strong>Dr. Amr A. Hassanain</strong>. It establishes the urban
    infrastructure context of New Assiut City, defines the engineering and computational problems addressed by the platform,
    and specifies the project objectives, scope, expected outcomes, technology stack, and verified deliverables.
  </p>

  <h2>1.1 Project Title &amp; Academic Context</h2>
  <p>
    The project is formally titled <strong>&ldquo;New Assiut City Water Distribution Network &mdash; Hydraulic&ndash;Stochastic
    Digital Twin &amp; Multi-Agent Reliability Analytics Platform (v27).&rdquo;</strong> It is led by
    <strong>Ahmed Shaban Abdalla Mahfouz</strong> (ID: <code>42510215</code>, Team Leader) within the Faculty of Computers
    and Artificial Intelligence at Sphinx University (Academic Year 2025&ndash;2026). The platform is open-source, fully
    reproducible from a single Git repository, and deployed live at
    <code>https://ahmedshaban0.github.io/new-assiut-water-sim/</code>.
  </p>

  <h2>1.2 Background</h2>
  <p>
    New Assiut City is one of Egypt's third-generation new urban communities, built on the eastern desert plateau of Assiut
    Governorate at ground elevations ranging from roughly <strong>72 m to 120 m</strong> above sea level. Because the city
    sits far above the Nile Valley floor, potable water must be abstracted from an east-bank Nile intake north of the Assiut
    concrete bridge, pumped through a <strong>22 km DN800 raw-water transmission main</strong> (documented by Chemonics /
    USAID, January 2013), treated at the <strong>New Assiut Water Treatment Plant (405 L/s = 35,000 m&sup3;/day)</strong>,
    and boosted into three distinct hydraulic pressure zones (HGL <strong>124 m</strong>, <strong>136 m</strong>, and
    <strong>148 m</strong>) serving <strong>85,344 residents across 61 official residential, social-housing, industrial,
    and university areas</strong>.
  </p>
  <p>
    Managing such a multi-zone desert network presents acute operational risks. Peak hourly demand
    (<strong>517.77 L/s</strong>) already exceeds continuous treatment plant production (<strong>405 L/s</strong>) by
    27.8%, meaning daily service continuity depends on coordinated tank cycling (<strong>14,000 m&sup3;</strong> active
    storage across five operational tanks). Furthermore, major transmission incidents&mdash;such as the documented
    <strong>13 December DN500 ring-road main break</strong> near Sphinx University and Assiut National University&mdash;can
    instantly depressurize entire residential districts if isolation valves, emergency water tankers, and repair crews are
    not coordinated quantitatively.
  </p>

  <h2>1.3 Problem Statement</h2>
  <p>
    Conventional municipal water planning in developing urban networks suffers from five interrelated technical gaps that
    this project directly solves:
  </p>
  <ol>
    <li><strong>Static One-Day Hydraulic Snapshots Hide Multi-Year Risk:</strong> Traditional deterministic 24-hour checks
        often report &ldquo;zero deficit,&rdquo; masking rare but severe multi-hour shortages caused by stochastic pipe
        breaks, treatment plant outages, and simultaneous peak demand.</li>
    <li><strong>Fragmented Data &amp; Unreconciled City Divisions:</strong> Earlier design spreadsheets mixed incompatible
        city divisions (11 abstract DMAs, 50 districts, and 61 official areas), unsourced intake coordinates, and unverified
        population-growth claims (claiming capacity for 175,000 residents without hydraulic verification).</li>
    <li><strong>Unrealistic Valve &amp; Tank Control Logic:</strong> Tight 10% level bands induced severe mechanical chatter
        (over <strong>1,821&ndash;2,603 inlet valve cycles/year</strong> on <code>T-RH</code>) while leaving the 2,000 m&sup3;
        Zone 1 elevated tank (<code>T-Z1</code>) virtually idle (1.7 cycles/year).</li>
    <li><strong>Absence of Human &amp; Emergency Response Modeling:</strong> Pure pipe-network models ignore real Egyptian
        urban coping mechanisms&mdash;specifically household rooftop storage tanks (and their post-outage refill surges),
        emergency water tanker fleets, and spatially routed repair crews.</li>
    <li><strong>Lack of an Accessible Decision-Support Interface:</strong> Utility engineers and decision makers rarely have
        an interactive, geospatial 3D/2D digital twin capable of replaying real main breaks, running live parameterized
        Monte Carlo experiments, and exporting auditable CSV datasets.</li>
  </ol>

  <h2>1.4 Project Objectives</h2>
  <ul>
    <li><strong>Single Source of Truth:</strong> Unify all 61 official service areas, 11 physical feeders, 3 pressure zones,
        7 storage tanks, 5 pump groups, and 5 PRVs into a single validated JSON specification (<code>design_v27-final.json</code>).</li>
    <li><strong>Coupled Hydraulic&ndash;Stochastic Simulation:</strong> Build both a real <strong>WNTR / EPANET 2.2 PDD</strong>
        hydraulic solver and a deterministic <strong>SimPy Monte Carlo</strong> engine with SHA-256 independent RNG streams
        and exact mass conservation (<code>err &lt; 10<sup>&minus;9</sup> m&sup3;</code>).</li>
    <li><strong>Multi-Agent Emergency Modeling:</strong> Quantify the reliability impact of household rooftop tanks,
        emergency water tankers (0&ndash;6 trucks), and priority/nearest/severity repair crew dispatch.</li>
    <li><strong>Smart Control Optimization:</strong> Benchmark <code>legacy</code>, <code>hysteresis</code>, and
        <code>demand_aware</code> control policies to eliminate valve chatter and activate <code>T-Z1</code> peak-shaving.</li>
    <li><strong>Real-World Incident Replay &amp; Capacity Stress Testing:</strong> Deterministically replay the documented
        <strong>13 December DN500 main break</strong> (5 h documented + 12 h extended sensitivity) and execute 15 structured
        scenarios (Experiments A&ndash;J) with 95% Student-<em>t</em> confidence intervals.</li>
    <li><strong>Interactive 3D/2D Web Digital Twin:</strong> Deliver a browser-accessible 3D GIS digital twin and 10-section
        engineering analytics workspace with an in-browser TypeScript simulation port for static GitHub Pages hosting.</li>
  </ul>

  <h2>1.5 Project Scope</h2>
  <p>
    The project spans the full computational engineering lifecycle across four bounded dimensions:
  </p>
  <ul>
    <li><strong>Geographic &amp; Asset Scope:</strong> New Assiut City potable water network from the schematic east-bank
        Nile intake and 22 km DN800 raw main through the 405 L/s treatment plant, 11 physical feeders, and 61 official
        service areas (53 PDF-traced polygons + 8/10 map-estimated boundaries). Internal tertiary street-level pipes inside
        individual residential blocks are explicitly out of scope and represented by a documented 1.0 bar internal head-loss
        allowance.</li>
    <li><strong>Simulation &amp; Analytical Scope:</strong> 24-hour EPANET 2.2 PDD extended-period simulation (EPS),
        coupled pipe-break hydraulics, 30-year Monte Carlo annual simulations (8,760 counted hours after 720-hour warm-up),
        paired attribution, 15 stress experiments (A&ndash;J), and 14 formal verification checks.</li>
    <li><strong>Software &amp; Visualization Scope:</strong> Python simulation backend, automated unit test suites (23 Python
        + 11 TypeScript), React 19 + MapLibre GL JS + Three.js 3D/2D web twin, and GitHub Actions CI/CD deployment.</li>
  </ul>

  <h2>1.6 Expected Outcomes</h2>
  <p>
    Upon completion, the platform delivers: (1) an auditable, zero-error mass-balance simulation suite whose every statistic
    is deterministically reproducible from fixed SHA-256 seeds; (2) quantified, decision-ready recommendations on treatment
    plant expansion timing (prior to 110,000 residents), zero-CapEx valve hysteresis control, and emergency tanker sizing;
    (3) transparent disclosure of all modeling assumptions and honest reporting of the 13/14 validation result; and (4) a
    publicly accessible interactive 3D Web Digital Twin suitable for both academic evaluation and municipal stakeholder review.
  </p>

  <h2>1.7 Tools &amp; Technology Stack</h2>
  <table>
    <thead>
      <tr><th style="width:22%;">Layer / Phase</th><th style="width:30%;">Tools &amp; Libraries</th><th style="width:48%;">Engineering Purpose</th></tr>
    </thead>
    <tbody>
      <tr><td><strong>Hydraulic Modeling</strong></td><td>WNTR, EPANET 2.2 (PDD), Python 3.12</td><td>24-hour Extended Period Simulation (EPS), Pressure-Driven Demand (PDD), Hazen&ndash;Williams head loss, coupled pipe-break isolation</td></tr>
      <tr><td><strong>Stochastic &amp; Agent Engine</strong></td><td>SimPy, NumPy, SciPy, SHA-256 RNG</td><td>Discrete-event failure/repair modeling, 30-rep Monte Carlo, paired attribution, M/M/c crew queueing, rooftop tanks &amp; tanker dispatch</td></tr>
      <tr><td><strong>Statistical Plotting</strong></td><td>Matplotlib, Pandas</td><td>Automated generation of 8 publication-grade figures (tank profiles, warm-up, sensitivity cliff, 95% CI comparisons)</td></tr>
      <tr><td><strong>3D/2D Web Digital Twin</strong></td><td>React 19, TypeScript, Vite 7, MapLibre GL JS, Three.js / R3F</td><td>Interactive 3D satellite orthophoto (0.46 m/px), 9,174 extruded 3D buildings, animated 3D tankers &amp; citizens, 10-section analytics dashboard</td></tr>
      <tr><td><strong>State, Validation &amp; Styling</strong></td><td>Zustand, Zod, Tailwind CSS, Web Workers</td><td>Strict JSON schema contract enforcement, off-thread GeoJSON projection, responsive dark-glass Nile-to-Desert UI</td></tr>
      <tr><td><strong>QA, Testing &amp; CI/CD</strong></td><td>Python <code>unittest</code>, Node 22 Test Runner, GitHub Actions</td><td>23 Python tests + 11 Web tests + 14 formal validation checks + automated GitHub Pages static deployment</td></tr>
    </tbody>
  </table>
  <div class="table-caption">Table 1-1 Technology Stack and Tooling Across Project Layers</div>

  <h2>1.8 Project Deliverables</h2>
  <table>
    <thead>
      <tr><th style="width:28%;">Deliverable</th><th style="width:24%;">Repository Path</th><th style="width:48%;">Description</th></tr>
    </thead>
    <tbody>
      <tr><td><strong>Design Source of Truth</strong></td><td><code>design/design_v27-final.json</code></td><td>Master engineering specification: 61 areas, 11 feeders, 3 zones, 7 tanks, 5 pump groups, 5 PRVs, standby generation</td></tr>
      <tr><td><strong>Hydraulic &amp; SimPy Suite</strong></td><td><code>simulation/*.py</code>, <code>epanet/*.inp</code></td><td>EPANET 2.2 PDD model, SimPy engine, agent layer, 13 Dec break replay, Experiments A&ndash;J, 14-check validator</td></tr>
      <tr><td><strong>3D/2D Web Digital Twin</strong></td><td><code>web/</code> (Live on GitHub Pages)</td><td>Interactive 3D GIS twin, in-browser TypeScript simulation port, 10-section engineering dashboard, CSV export</td></tr>
      <tr><td><strong>Engineering &amp; QA Reports</strong></td><td><code>docs/*.md</code>, <code>ASSUMPTIONS.md</code></td><td>Final Engineering Report, Formal Validation Report (13/14 PASS), Before/After Reconciliation, Assumptions Registry</td></tr>
      <tr><td><strong>Cartographic Maps &amp; Figures</strong></td><td><code>maps/</code>, <code>simulation/figures/</code></td><td>2 high-resolution network maps + 8 statistical &amp; hydraulic simulation figures</td></tr>
      <tr><td><strong>Technical Documentation PDF</strong></td><td><code>docs/New_Assiut_Water_...pdf</code></td><td>This comprehensive Sphinx University graduation project documentation</td></tr>
    </tbody>
  </table>
  <div class="table-caption">Table 1-2 Complete Project Deliverables</div>

  <div class="chapter-summary">
    <h4>Chapter 1 Summary</h4>
    <p style="margin:0;">
      This chapter introduced the New Assiut City Water Distribution Network Digital Twin project, framed the operational
      and analytical challenges of a multi-zone desert water system operating above continuous plant capacity during peak
      hours, and outlined the objectives, scope, technology stack, and concrete deliverables verified in the repository.
    </p>
  </div>
</div>
"""


def build_chapter_2() -> str:
    return """
<!-- ==================== CHAPTER 2 ==================== -->
<div class="chapter-break">
  <h1 class="chapter-title"><span class="ch-num">2</span>Software Analysis, Feasibility &amp; Stakeholder Study</h1>
  <p>
    Before designing the computational models and web architecture, a structured software analysis was conducted to examine
    the operational problem, survey existing water-network modeling paradigms, evaluate technical and economic feasibility,
    define formal functional and non-functional requirements, and map stakeholder needs and engagement priorities.
  </p>

  <h2>2.1 Problem Analysis &amp; Target User Groups</h2>
  <p>
    Water utilities operating in newly established desert cities face simultaneous hydraulic, mechanical, and demographic
    pressures. While commercial hydraulic solvers (such as standalone EPANET or WaterGEMS) compute deterministic pressures
    for a single day, they do not natively integrate stochastic failure processes, repair-crew queueing, household rooftop
    storage behavior, emergency tanker dispatching, or interactive 3D public/operator visualization. Conversely, generic
    discrete-event simulators lack physically grounded Hazen&ndash;Williams hydraulics and Pressure-Driven Demand (PDD).
    Our platform bridges both domains for four primary user groups:
  </p>
  <ul>
    <li><strong>Municipal Water Utility Operators (NUCA / Assiut Water Company):</strong> Monitor tank levels, valve
        cycling wear, pump redundancy, and pressure margins across the 61 areas.</li>
    <li><strong>Emergency Response &amp; Maintenance Dispatchers:</strong> Replay main breaks (e.g., 13 December DN500),
        identify depressurized zones, and prioritize emergency water tankers and repair crews.</li>
    <li><strong>Urban &amp; Hydraulic Planning Engineers:</strong> Evaluate population growth capacity limits
        (85.3k &rarr; 110k &rarr; 135k+), pump outage resilience, and capital expansion timing.</li>
    <li><strong>Academic Supervisors &amp; Researchers:</strong> Audit mathematical equations, verify mass conservation,
        inspect reproducible SHA-256 simulation runs, and export structured CSV datasets.</li>
  </ul>

  <h2>2.2 Definitions, Acronyms &amp; Abbreviations</h2>
  <table>
    <thead><tr><th style="width:18%;">Acronym</th><th style="width:32%;">Full Term</th><th style="width:50%;">Domain Meaning in This Project</th></tr></thead>
    <tbody>
      <tr><td><strong>PDD</strong></td><td>Pressure-Driven Demand</td><td>EPANET 2.2 mode where delivered nodal demand scales with available pressure between <em>P<sub>min</sub></em> (0 m) and <em>P<sub>req</sub></em> (15 m).</td></tr>
      <tr><td><strong>HGL</strong></td><td>Hydraulic Grade Line</td><td>Total piezometric head (elevation + pressure head, in meters): Zone 1 = 124 m, Zone 2 = 136 m, Zone 3 = 148 m.</td></tr>
      <tr><td><strong>PRV</strong></td><td>Pressure-Reducing Valve</td><td>Continuously modulating hydraulic valve maintaining a fixed downstream HGL setpoint regardless of upstream head.</td></tr>
      <tr><td><strong>EPS</strong></td><td>Extended Period Simulation</td><td>Time-varying hydraulic simulation (24-hour diurnal cycle in 1-hour steps) tracking tank filling and draining.</td></tr>
      <tr><td><strong>MTBF / MTTR</strong></td><td>Mean Time Between Failures / To Repair</td><td>Stochastic reliability parameters governing exponential inter-arrival and repair durations for pipes, pumps, and plant.</td></tr>
      <tr><td><strong>NRW</strong></td><td>Non-Revenue Water</td><td>Physical leakage and unbilled water; transparently folded into gross 200 L/cap/day design demand here.</td></tr>
      <tr><td><strong>NUCA</strong></td><td>New Urban Communities Authority</td><td>Egyptian authority overseeing New Assiut City urban planning and municipal water infrastructure.</td></tr>
      <tr><td><strong>TWL</strong></td><td>Top Water Level</td><td>Maximum water surface elevation inside a storage tank (e.g., <code>T-Z1</code> TWL = 136 m; <code>T-RH</code> TWL = 148 m).</td></tr>
    </tbody>
  </table>
  <div class="table-caption">Table 2-1 Key Engineering &amp; Software Acronyms</div>

  <h2>2.3 Related Work &amp; Comparative Positioning</h2>
  <table>
    <thead><tr><th style="width:22%;">System / Paradigm</th><th style="width:20%;">Hydraulics</th><th style="width:20%;">Stochastic &amp; Agents</th><th style="width:18%;">3D Web Twin</th><th style="width:20%;">Key Limitation Addressed</th></tr></thead>
    <tbody>
      <tr><td><strong>Standalone EPANET 2.2</strong></td><td>Full PDD / DDA</td><td>None (deterministic)</td><td>Desktop 2D only</td><td>No Monte Carlo reliability, no repair queues, no emergency tankers</td></tr>
      <tr><td><strong>Commercial WaterGEMS</strong></td><td>Full hydraulic + SCADA</td><td>Limited / High license cost</td><td>Proprietary GIS</td><td>Prohibitive licensing cost; no open reproducible Python/SHA-256 pipeline</td></tr>
      <tr><td><strong>Pure SimPy Reliability Models</strong></td><td>Simplified tank balance</td><td>Full DES &amp; queueing</td><td>Plots only</td><td>Lacks pressure-driven nodal hydraulics and elevation-based shortfall</td></tr>
      <tr><td><strong>New Assiut Digital Twin (Ours)</strong></td><td><strong>WNTR/EPANET 2.2 PDD + Elevation HGL</strong></td><td><strong>SimPy MC (SHA-256) + HH/Tanker/Crew Agents</strong></td><td><strong>3D/2D Satellite + Browser Port</strong></td><td><strong>Open-source, 100% reproducible, zero-license cost, live web deployment</strong></td></tr>
    </tbody>
  </table>
  <div class="table-caption">Table 2-2 Comparison Between Existing Approaches and the Proposed Digital Twin</div>

  <h2>2.4 Feasibility Study</h2>
  <h3>2.4.1 Technical Feasibility</h3>
  <p>
    The architecture is built entirely on mature, industry-standard open-source technologies: Python 3.12 with WNTR/EPANET
    2.2 and SimPy for backend physics and stochastic modeling, and React 19 + TypeScript + MapLibre GL JS + Three.js for
    interactive 3D geospatial rendering. A single simulated operational year runs in <strong>~1.5 seconds</strong> in Python
    (and under 100 ms in the TypeScript browser port), making 30-replication Monte Carlo studies feasible on standard
    university laptops without cloud GPU clusters.
  </p>
  <h3>2.4.2 Economic Feasibility</h3>
  <p>
    All software dependencies, geospatial vector layers (Microsoft ML Building Footprints, OpenStreetMap roads, Copernicus
    Sentinel-2), and static hosting (GitHub Pages + GitHub Actions CI/CD) incur <strong>zero direct software licensing
    cost (0 EGP)</strong>. Operationally, the platform identifies zero-CapEx control improvements (hysteresis valve deadband
    cutting <code>T-RH</code> mechanical wear by <strong>40.5%</strong>) and quantifies the high return on investment of
    standby generation (Package A: 30&ndash;43M EGP preventing 28+ h/yr of catastrophic power-outage deficits) and
    4 emergency water tankers (cutting unserved water by <strong>50.4%</strong>).
  </p>
  <h3>2.4.3 Organizational &amp; Operational Feasibility</h3>
  <p>
    Because the platform deploys as a zero-install web application with a bilingual Arabic/English interface, non-technical
    municipal operators can inspect the 61 official areas, replay the 13 December break, and export CSV reports directly from
    any modern browser without installing Python or EPANET locally.
  </p>

  <h2>2.5 System Use Cases</h2>
  <div class="figure-block">
    <svg viewBox="0 0 760 285" width="100%" style="max-width: 680px; border:1px solid #CBD5E1; border-radius:6px; background:#F8FAFC;">
      <!-- System Boundary -->
      <rect x="175" y="14" width="410" height="256" rx="10" fill="#FFFFFF" stroke="#1B365D" stroke-width="2" stroke-dasharray="6,4"/>
      <text x="380" y="34" text-anchor="middle" font-size="11.5" font-weight="700" fill="#1B365D">New Assiut Water Digital Twin Platform</text>

      <!-- Actors Left -->
      <g transform="translate(55,65)" stroke="#1B365D" stroke-width="1.8" fill="none">
        <circle cx="0" cy="-14" r="9" fill="#E0F2FE"/>
        <line x1="0" y1="-5" x2="0" y2="16"/>
        <line x1="-12" y1="2" x2="12" y2="2"/>
        <line x1="0" y1="16" x2="-10" y2="30"/>
        <line x1="0" y1="16" x2="10" y2="30"/>
        <text x="0" y="45" text-anchor="middle" font-size="9.5" font-weight="700" stroke="none" fill="#0F172A">Utility Operator</text>
      </g>
      <g transform="translate(55,195)" stroke="#0E7490" stroke-width="1.8" fill="none">
        <circle cx="0" cy="-14" r="9" fill="#E0F2FE"/>
        <line x1="0" y1="-5" x2="0" y2="16"/>
        <line x1="-12" y1="2" x2="12" y2="2"/>
        <line x1="0" y1="16" x2="-10" y2="30"/>
        <line x1="0" y1="16" x2="10" y2="30"/>
        <text x="0" y="45" text-anchor="middle" font-size="9.5" font-weight="700" stroke="none" fill="#0F172A">Emergency Dispatcher</text>
      </g>

      <!-- Actors Right -->
      <g transform="translate(705,65)" stroke="#E87722" stroke-width="1.8" fill="none">
        <circle cx="0" cy="-14" r="9" fill="#FFEDD5"/>
        <line x1="0" y1="-5" x2="0" y2="16"/>
        <line x1="-12" y1="2" x2="12" y2="2"/>
        <line x1="0" y1="16" x2="-10" y2="30"/>
        <line x1="0" y1="16" x2="10" y2="30"/>
        <text x="0" y="45" text-anchor="middle" font-size="9.5" font-weight="700" stroke="none" fill="#0F172A">Hydraulic Engineer</text>
      </g>
      <g transform="translate(705,195)" stroke="#475569" stroke-width="1.8" fill="none">
        <circle cx="0" cy="-14" r="9" fill="#F1F5F9"/>
        <line x1="0" y1="-5" x2="0" y2="16"/>
        <line x1="-12" y1="2" x2="12" y2="2"/>
        <line x1="0" y1="16" x2="-10" y2="30"/>
        <line x1="0" y1="16" x2="10" y2="30"/>
        <text x="0" y="45" text-anchor="middle" font-size="9.5" font-weight="700" stroke="none" fill="#0F172A">Academic Reviewer</text>
      </g>

      <!-- Use Cases -->
      <g font-size="9.2" font-weight="600" fill="#0F172A" text-anchor="middle">
        <ellipse cx="295" cy="70" rx="95" ry="18" fill="#EFF6FF" stroke="#1B365D" stroke-width="1.4"/>
        <text x="295" y="73">UC-1: Explore 3D/2D GIS Twin</text>

        <ellipse cx="475" cy="70" rx="92" ry="18" fill="#FFF7ED" stroke="#E87722" stroke-width="1.4"/>
        <text x="475" y="73">UC-2: Run EPANET PDD &amp; SimPy</text>

        <ellipse cx="295" cy="128" rx="95" ry="18" fill="#ECFEFF" stroke="#0E7490" stroke-width="1.4"/>
        <text x="295" y="131">UC-3: Replay 13 Dec Main Break</text>

        <ellipse cx="475" cy="128" rx="92" ry="18" fill="#EFF6FF" stroke="#1B365D" stroke-width="1.4"/>
        <text x="475" y="131">UC-4: Compare Control Policies</text>

        <ellipse cx="295" cy="186" rx="95" ry="18" fill="#ECFEFF" stroke="#0E7490" stroke-width="1.4"/>
        <text x="295" y="189">UC-5: Dispatch Tankers &amp; Crews</text>

        <ellipse cx="475" cy="186" rx="92" ry="18" fill="#FFF7ED" stroke="#E87722" stroke-width="1.4"/>
        <text x="475" y="189">UC-6: Run Stress Scenarios A&ndash;J</text>

        <ellipse cx="385" cy="240" rx="125" ry="18" fill="#F1F5F9" stroke="#475569" stroke-width="1.4"/>
        <text x="385" y="243">UC-7: Audit 14 Validation Checks &amp; Export CSV</text>
      </g>

      <!-- Connectors -->
      <g stroke="#64748B" stroke-width="1.1">
        <line x1="72" y1="68" x2="200" y2="70"/>
        <line x1="72" y1="74" x2="200" y2="128"/>
        <line x1="72" y1="192" x2="200" y2="128"/>
        <line x1="72" y1="196" x2="200" y2="186"/>
        <line x1="688" y1="68" x2="567" y2="70"/>
        <line x1="688" y1="74" x2="567" y2="128"/>
        <line x1="688" y1="80" x2="567" y2="186"/>
        <line x1="688" y1="195" x2="567" y2="186"/>
        <line x1="688" y1="202" x2="510" y2="240"/>
      </g>
    </svg>
    <div class="figure-caption">Figure 2-1 System Use Case Diagram Showing Primary Actors and Core Platform Capabilities</div>
  </div>

  <h2>2.6 Functional &amp; Non-Functional Requirements</h2>
  <table>
    <thead><tr><th style="width:10%;">ID</th><th style="width:20%;">Category</th><th style="width:70%;">Requirement Specification</th></tr></thead>
    <tbody>
      <tr><td><strong>FR-1</strong></td><td>Single Design Source</td><td>All simulation modules, validation scripts, and web views shall ingest network assets exclusively from <code>design/design_v27-final.json</code> and <code>web/src/data/real_areas.json</code>.</td></tr>
      <tr><td><strong>FR-2</strong></td><td>Hydraulic Solver</td><td>The platform shall execute 24-hour EPANET 2.2 PDD hydraulic simulations across all 61 service areas and support coupled pipe-break isolation.</td></tr>
      <tr><td><strong>FR-3</strong></td><td>Stochastic Engine</td><td>The SimPy engine shall simulate 8,760 operational hours (excluding a 720-hour warm-up) with independent SHA-256 RNG streams per asset and exact elevation-aware allocation.</td></tr>
      <tr><td><strong>FR-4</strong></td><td>Multi-Agent Layer</td><td>The engine shall model household rooftop tanks (with refill surge), 0&ndash;6 emergency water tankers, and priority/nearest/severity repair crew dispatch.</td></tr>
      <tr><td><strong>FR-5</strong></td><td>Control &amp; Scenarios</td><td>Users shall compare <code>legacy</code>, <code>hysteresis</code>, and <code>demand_aware</code> control policies, replay the 13 December break (5 h / 12 h), and inspect Experiments A&ndash;J with 95% CIs.</td></tr>
      <tr><td><strong>FR-6</strong></td><td>3D/2D Web Twin</td><td>The web app shall provide seamless 3D/2D map morphing, satellite/dark/X-Ray/Sentinel-2 layers, live browser simulation, 10 dashboard tabs, and BOM-prefixed CSV export.</td></tr>
      <tr><td><strong>NFR-1</strong></td><td>Mass Conservation</td><td>System water mass balance error and demand&ndash;supply conservation error shall remain strictly below <code>0.001 m&sup3;</code> (achieved: <code>0.000000 m&sup3;</code>).</td></tr>
      <tr><td><strong>NFR-2</strong></td><td>Determinism</td><td>Repeated simulation runs with identical seeds shall yield zero-difference bit-reproducible metrics across paired experiments.</td></tr>
      <tr><td><strong>NFR-3</strong></td><td>Rendering Performance</td><td>The 3D WebGL scene shall remain under 40 active draw calls via instanced/merged meshes and offload GeoJSON projection to a Web Worker.</td></tr>
      <tr><td><strong>NFR-4</strong></td><td>Scientific Transparency</td><td>Unpublished coordinates, assumed parameters, and any failed validation test (<code>AREA-14</code> 1.44 bar) shall be disclosed explicitly without hiding or tuning away defects.</td></tr>
    </tbody>
  </table>
  <div class="table-caption">Table 2-3 Functional (FR) and Non-Functional (NFR) Requirements</div>

  <h2>2.7 Stakeholder Analysis &amp; Power&ndash;Interest Matrix</h2>
  <table>
    <thead><tr><th style="width:24%;">Quadrant</th><th style="width:32%;">Stakeholders</th><th style="width:44%;">Engagement Strategy &amp; Value Delivered</th></tr></thead>
    <tbody>
      <tr><td><strong>Manage Closely</strong><br/><em>(High Power, High Interest)</em></td><td>Academic Supervisor (Dr. Amr A. Hassanain); Sphinx University Evaluation Committee; Project Team</td><td>Continuous milestone reviews, 14-check formal validation report, full code reproducibility, and interactive live demonstration.</td></tr>
      <tr><td><strong>Keep Satisfied</strong><br/><em>(High Power, Low Interest)</em></td><td>NUCA Executive Planners; Assiut Water &amp; Wastewater Company Management</td><td>Executive KPI summary, quantified population capacity cliff (110k&ndash;135k), and CapEx/OpEx recommendations (plant expansion, standby generation).</td></tr>
      <tr><td><strong>Keep Informed</strong><br/><em>(Low Power, High Interest)</em></td><td>Network Operations Engineers; Maintenance Crew Leads; Emergency Tanker Coordinators</td><td>13 December break replay, hysteresis valve-wear reduction (-40.5%), tanker fleet sizing (-50.4% unserved), and 61-area vulnerability ranking.</td></tr>
      <tr><td><strong>Monitor</strong><br/><em>(Low Power, Low Interest)</em></td><td>New Assiut City Residents &amp; University Campuses (Sphinx, Assiut National, Technological)</td><td>Transparent service-continuity metrics, rooftop storage buffering insights, and exclusion of private-tank campuses from public tanker queues.</td></tr>
    </tbody>
  </table>
  <div class="table-caption">Table 2-4 Stakeholder Power&ndash;Interest Matrix and Engagement Strategy</div>

  <div class="chapter-summary">
    <h4>Chapter 2 Summary</h4>
    <p style="margin:0;">
      This chapter analyzed the operational gap between deterministic hydraulic solvers and stochastic utility planning,
      confirmed technical, economic, and organizational feasibility, mapped seven core use cases, defined ten formal
      functional and non-functional requirements, and structured stakeholder engagement via a Power&ndash;Interest Matrix.
    </p>
  </div>
</div>
"""


def build_chapter_3(map_nile_uri: str, map_city_uri: str) -> str:
    return f"""
<!-- ==================== CHAPTER 3 ==================== -->
<div class="chapter-break">
  <h1 class="chapter-title"><span class="ch-num">3</span>Physical Network Design &amp; Data Architecture</h1>
  <p>
    A defining architectural principle of this project is the <strong>Single Source of Truth</strong> pattern: every hydraulic
    node, pipe diameter, tank elevation, pump curve, PRV setpoint, and service-area boundary is stored once in
    <code>design/design_v27-final.json</code> and <code>web/src/data/real_areas.json</code>. Both the Python simulation
    suite and the React/TypeScript web build pipeline derive their models directly from these files, eliminating manual
    transcription drift.
  </p>

  <h2>3.1 System Baseline &amp; Three-Zone Pressure Hierarchy</h2>
  <p>
    New Assiut City's potable water infrastructure serves <strong>85,344 residents</strong> across <strong>61 official
    service areas</strong> (53 traced directly from official project plans and 8/10 map-estimated expansion parcels without
    published polygon boundaries). Gross per-capita demand is <strong>200 L/capita/day</strong> (incorporating non-revenue
    water and a 12% non-residential/institutional allowance), producing a city-wide mean demand of
    <strong>221.28 L/s</strong> (19,118.6 m&sup3;/day). Applying the seasonal max-day factor (<em>k<sub>max</sub></em> = 1.30)
    and diurnal peak-hour factor (<em>k<sub>ph</sub></em> = 1.80) yields a design peak hourly demand of
    <strong>517.77 L/s</strong> (combined peak multiplier = 2.34).
  </p>
  <p>
    Because ground elevations rise from <strong>72 m</strong> at the treatment plant to over <strong>120 m</strong> in the
    southern and Al-Rehab highlands, the city is hydraulically partitioned into <strong>three pressure zones</strong>
    governed by strict design criteria (maximum pipe velocity <em>v<sub>max</sub></em> = 1.5 m/s, maximum friction loss
    <em>h<sub>f,max</sub></em> = 5.0 m at Hazen&ndash;Williams <em>C</em> = 130, minimum inlet pressure 2.5 bar /
    worst-customer pressure 1.5 bar after a 1.0 bar internal-network allowance, maximum static pressure 6.0 bar, and fire
    flow 15 L/s for 2 hours = 108 m&sup3;):
  </p>

  <div class="figure-block">
    <svg viewBox="0 0 760 230" width="100%" style="max-width: 690px; border:1px solid #CBD5E1; border-radius:6px; background:#F8FAFC;">
      <!-- Title -->
      <text x="380" y="20" text-anchor="middle" font-size="11" font-weight="700" fill="#1B365D">Three-Zone Hydraulic Elevation &amp; Storage Hierarchy (New Assiut City v27)</text>
      <!-- Intake -->
      <rect x="14" y="92" width="96" height="58" rx="6" fill="#E0F2FE" stroke="#0E7490" stroke-width="1.6"/>
      <text x="62" y="112" text-anchor="middle" font-size="9" font-weight="700" fill="#0C4A6E">Nile Intake</text>
      <text x="62" y="125" text-anchor="middle" font-size="8" fill="#334155">East Bank (55 m)</text>
      <text x="62" y="138" text-anchor="middle" font-size="7.5" fill="#64748B">Schematic Point</text>

      <!-- Raw Main Arrow -->
      <line x1="110" y1="121" x2="178" y2="121" stroke="#0E7490" stroke-width="2.6"/>
      <polygon points="178,121 170,116 170,126" fill="#0E7490"/>
      <text x="144" y="112" text-anchor="middle" font-size="7.8" font-weight="700" fill="#0E7490">2&times;DN800</text>
      <text x="144" y="135" text-anchor="middle" font-size="7.5" fill="#475569">22 km Raw Main</text>

      <!-- Plant -->
      <rect x="178" y="72" width="132" height="98" rx="6" fill="#1B365D" stroke="#0F172A" stroke-width="1.6"/>
      <text x="244" y="92" text-anchor="middle" font-size="9.5" font-weight="700" fill="#FFFFFF">Treatment Plant</text>
      <text x="244" y="106" text-anchor="middle" font-size="8.5" fill="#BAE6FD">405 L/s (35,000 m&sup3;/d)</text>
      <text x="244" y="121" text-anchor="middle" font-size="8" fill="#E2E8F0">T-G1 + T-G2: 6,000 m&sup3;</text>
      <text x="244" y="134" text-anchor="middle" font-size="8" fill="#FDE68A">P-01: 4&times;135 L/s (N+1)</text>
      <text x="244" y="148" text-anchor="middle" font-size="7.6" fill="#CBD5E1">Fire Reserve: 108 m&sup3;</text>
      <text x="244" y="160" text-anchor="middle" font-size="7.3" fill="#94A3B8">(T-E1 1,000 m&sup3; isolated)</text>

      <!-- Branches to 3 Zones -->
      <path d="M310,92 L365,56 L395,56" fill="none" stroke="#0284C7" stroke-width="2.2"/>
      <polygon points="395,56 387,52 387,60" fill="#0284C7"/>
      <text x="352" y="50" text-anchor="middle" font-size="7.5" font-weight="700" fill="#0284C7">T1 (2&times;600)</text>

      <path d="M310,121 L395,121" fill="none" stroke="#0D9488" stroke-width="2.2"/>
      <polygon points="395,121 387,117 387,125" fill="#0D9488"/>
      <text x="352" y="114" text-anchor="middle" font-size="7.5" font-weight="700" fill="#0D9488">M500 (8.3 km)</text>

      <path d="M310,150 L365,186 L395,186" fill="none" stroke="#D97706" stroke-width="2.2"/>
      <polygon points="395,186 387,182 387,190" fill="#D97706"/>
      <text x="352" y="198" text-anchor="middle" font-size="7.5" font-weight="700" fill="#D97706">H900 (6.2 km)</text>

      <!-- Zone 1 -->
      <rect x="395" y="34" width="350" height="46" rx="5" fill="#EFF6FF" stroke="#0284C7" stroke-width="1.5"/>
      <text x="405" y="51" font-size="9.2" font-weight="700" fill="#0369A1">Zone 1 &mdash; HGL 124 m (Ground &le; 94 m)</text>
      <text x="405" y="66" font-size="8" fill="#334155">T-Z1 (2,000 m&sup3;, TWL 136 m) via P-05 (2&times;70) &bull; PRV-02 &amp; PRV-06 &bull; FEED-01..03</text>

      <!-- Zone 2 -->
      <rect x="395" y="96" width="350" height="50" rx="5" fill="#F0FDFA" stroke="#0D9488" stroke-width="1.5"/>
      <text x="405" y="113" font-size="9.2" font-weight="700" fill="#0F766E">Zone 2 &mdash; HGL 136 m (Ground 94&ndash;106 m)</text>
      <text x="405" y="128" font-size="8" fill="#334155">T-RN Ring-Road Tank (3,000 m&sup3;) + P-02 (3&times;85 L/s, 36 m) &bull; PRV-03 &bull; FEED-04..06</text>
      <text x="405" y="140" font-size="7.4" fill="#64748B">(T-RE 750 m&sup3; emergency standby &mdash; no booster, excluded from daily balance)</text>

      <!-- Zone 3 -->
      <rect x="395" y="162" width="350" height="50" rx="5" fill="#FFFBEB" stroke="#D97706" stroke-width="1.5"/>
      <text x="405" y="179" font-size="9.2" font-weight="700" fill="#B45309">Zone 3 &mdash; HGL 148 m (Ground &gt; 106 m)</text>
      <text x="405" y="194" font-size="8" fill="#334155">T-RH Al-Rehab Tank (3,000 m&sup3;) + P-03 (3&times;135, 44 m) + P-04 (2&times;65, 12 m)</text>
      <text x="405" y="206" font-size="7.4" fill="#64748B">PRV-04 &amp; PRV-05 sub-zone low-ground limiters (142 m HGL) &bull; FEED-07..11</text>
    </svg>
    <div class="figure-caption">Figure 3-1 Three-Zone Hydraulic Elevation, Transmission Trunk, and Active Storage Hierarchy</div>
  </div>

  <h2>3.2 Storage Tanks, Pump Stations, PRVs &amp; Standby Generation</h2>
  <p>
    A critical engineering audit conducted during this project distinguished between <strong>15,750 m&sup3; of nominal
    installed storage</strong> across 7 tanks and <strong>14,000 m&sup3; of physically active daily-cycling storage</strong>
    across 5 tanks. Two tanks&mdash;<code>T-E1</code> (1,000 m&sup3;, TWL 97 m, below Zone 1 HGL) and <code>T-RE</code>
    (750 m&sup3;, TWL 91 m, lacking a booster pump)&mdash;cannot cycle into the distribution network during normal daily
    operation. System-level fire reserve (<strong>108 m&sup3;</strong>) is allocated once on the plant clearwell
    (<code>T-G1 + T-G2</code>, dead storage = 228 m&sup3;), while distribution tanks carry a 2% bottom sediment allowance
    only (total system dead storage = <strong>423 m&sup3;</strong>).
  </p>

  <table>
    <thead>
      <tr><th>Tank ID</th><th>Name / Location</th><th>Type</th><th class="num">Capacity (m&sup3;)</th><th class="num">Ground (m)</th><th class="num">TWL (m)</th><th>Operational Role</th></tr>
    </thead>
    <tbody>
      <tr><td><code>T-G1</code></td><td>Plant Clearwell 1</td><td>Ground</td><td class="num">3,000</td><td class="num">72.0</td><td class="num">76.0</td><td>Active daily cycling + shared fire reserve</td></tr>
      <tr><td><code>T-G2</code></td><td>Plant Clearwell 2</td><td>Ground</td><td class="num">3,000</td><td class="num">72.0</td><td class="num">76.0</td><td>Active daily cycling + shared fire reserve</td></tr>
      <tr><td><code>T-RN</code></td><td>Ring-Road Tank (<span class="ar">خزان الدائري</span>)</td><td>Ground</td><td class="num">3,000</td><td class="num">100.0</td><td class="num">136.0*</td><td>Active Zone 2 balancing (fed by M500, boosted by P-02)</td></tr>
      <tr><td><code>T-RH</code></td><td>Al-Rehab Tank (<span class="ar">خزان الرحاب</span>)</td><td>Ground</td><td class="num">3,000</td><td class="num">104.0</td><td class="num">148.0*</td><td>Active Zone 3 balancing (fed by H900, boosted by P-03)</td></tr>
      <tr><td><code>T-Z1</code></td><td>Zone 1 Elevated Tank (Al-Rehab)</td><td>Elevated</td><td class="num">2,000</td><td class="num">104.0</td><td class="num">136.0</td><td>Active Zone 1 peak-shaving (filled by P-05, discharges via PRV-06)</td></tr>
      <tr><td><code>T-E1</code></td><td>Plant Elevated Tank</td><td>Elevated</td><td class="num">1,000</td><td class="num">72.0</td><td class="num">97.0</td><td><span class="badge-warn">Isolated</span> Below distribution HGL (plant wash/internal only)</td></tr>
      <tr><td><code>T-RE</code></td><td>East Roundabout Tank</td><td>Ground</td><td class="num">750</td><td class="num">87.0</td><td class="num">91.0</td><td><span class="badge-warn">Isolated</span> Emergency standby (no booster pump installed)</td></tr>
    </tbody>
  </table>
  <div class="table-caption">Table 3-1 Storage Tank Inventory (14,000 m&sup3; Active Daily Cycling / 15,750 m&sup3; Nominal Installed; *effective boosted HGL)</div>

  <table>
    <thead>
      <tr><th>Pump Group</th><th>Location / Role</th><th>Configuration (N+1)</th><th class="num">Unit Q (L/s)</th><th class="num">Head (m)</th><th>Standby Generator (24 h Fuel)</th><th class="num">Est. Gen Cost (M EGP)</th></tr>
    </thead>
    <tbody>
      <tr><td><code>P-01</code></td><td>Treatment Plant High-Lift</td><td>4 units (3 duty + 1 standby)</td><td class="num">135</td><td class="num">60</td><td>2&times;625 kVA (3,000 L fuel, ATS+VFD)</td><td class="num">17.5&ndash;25.0</td></tr>
      <tr><td><code>P-02</code></td><td>Ring-Road Booster (Zone 2)</td><td>3 units (2 duty + 1 standby)</td><td class="num">85</td><td class="num">36</td><td>2&times;150 kVA (1,000 L fuel, ATS+VFD)</td><td class="num">4.2&ndash;6.0</td></tr>
      <tr><td><code>P-03</code></td><td>Al-Rehab Booster (Zone 3)</td><td>3 units (2 duty + 1 standby)</td><td class="num">135</td><td class="num">44</td><td>2&times;250 kVA (1,500 L fuel, ATS+VFD)</td><td class="num">7.0&ndash;10.0</td></tr>
      <tr><td><code>P-04</code></td><td>Ebny Beitak 2 Booster (Zone 3)</td><td>2 units (1 duty + 1 standby)</td><td class="num">65</td><td class="num">12</td><td>2&times;50 kVA (300 L fuel, ATS)</td><td class="num">0.7&ndash;1.4</td></tr>
      <tr><td><code>P-05</code></td><td>T-Z1 Elevated Fill Pumps</td><td>2 units (1 duty + 1 standby)</td><td class="num">70</td><td class="num">6</td><td>Covered by Al-Rehab site bus</td><td class="num">Included</td></tr>
    </tbody>
  </table>
  <div class="table-caption">Table 3-2 Pumping Stations (N+1 Redundancy) and Standby Generation Schedule (Package A: 29.4&ndash;42.4 M EGP)</div>

  <table>
    <thead>
      <tr><th>PRV ID</th><th>Zone In &rarr; Out</th><th>Hydraulic Connection</th><th class="num">Valve Elev (m)</th><th class="num">HGL Out (m)</th><th class="num">Setpoint (bar)</th><th>Modulation Mode</th></tr>
    </thead>
    <tbody>
      <tr><td><code>PRV-02</code></td><td>2 &rarr; 1</td><td><code>T1</code> at <code>J-CORE</code> to Zone 1</td><td class="num">88.5</td><td class="num">124</td><td class="num">3.48</td><td>Continuous pilot (0 flips/yr)</td></tr>
      <tr><td><code>PRV-03</code></td><td>3 &rarr; 2</td><td><code>T-RH</code> outlet to <code>FEED-04</code> (Industrial/SH 1,6)</td><td class="num">104.0</td><td class="num">136</td><td class="num">3.14</td><td>Continuous pilot (0 flips/yr)</td></tr>
      <tr><td><code>PRV-04</code></td><td>3 &rarr; 3 (low)</td><td>Sub-zone <code>FEED-09</code> (ground &lt; 95 m)</td><td class="num">86.0</td><td class="num">142</td><td class="num">5.49</td><td>Continuous pilot (0 flips/yr)</td></tr>
      <tr><td><code>PRV-05</code></td><td>3 &rarr; 3 (low)</td><td>Sub-zone <code>FEED-10</code> (ground &lt; 95 m)</td><td class="num">83.0</td><td class="num">142</td><td class="num">5.78</td><td>Continuous pilot (0 flips/yr)</td></tr>
      <tr><td><code>PRV-06</code></td><td>1 &rarr; 1</td><td><code>T-Z1</code> (TWL 136 m) to Zone 1 peak-shaving</td><td class="num">104.0</td><td class="num">124</td><td class="num">1.96</td><td>Continuous pilot (0 flips/yr)</td></tr>
    </tbody>
  </table>
  <div class="table-caption">Table 3-3 Pressure-Reducing Valve (PRV) Schedule</div>

  <h2>3.3 Transmission Trunks &amp; Physical Feeder Schedule</h2>
  <p>
    Pipe materials follow municipal Egyptian standards: <strong>Ductile Iron (PN10)</strong> for diameters
    &ge; DN300 mm and <strong>HDPE PE100 (PN16)</strong> for diameters &le; DN250 mm. Excluding the twin 22 km DN800
    raw-water mains, the city transmission and primary feeder backbone totals <strong>37.34 km</strong> across 8 diameters
    (DN200: 3,482 m; DN250: 5,554 m; DN300: 5,643 m; DN400: 3,584 m; DN500: 8,335 m; DN600: 4,132 m; DN900: 6,208 m;
    DN1000 manifold: 398 m).
  </p>

  <table>
    <thead>
      <tr><th>Pipe / Trunk ID</th><th>From &rarr; To</th><th class="num">DN (mm)</th><th class="num">Length (m)</th><th>Material &amp; Class</th><th>Hydraulic Role</th></tr>
    </thead>
    <tbody>
      <tr><td><code>R-01 / R-02</code></td><td><code>INTAKE</code> &rarr; <code>PLANT</code></td><td class="num">2&times;800</td><td class="num">22,000</td><td>Ductile Iron PN10</td><td>Raw-water transmission from Nile east bank (Chemonics/USAID 2013)</td></tr>
      <tr><td><code>MAN-01</code></td><td><code>PLANT</code> &rarr; <code>PLANT-OUTLET</code></td><td class="num">1000</td><td class="num">398</td><td>Ductile Iron PN10</td><td>Shared plant outlet manifold feeding T1, M500, and H900</td></tr>
      <tr><td><code>T1-01 / T1-02</code></td><td><code>PLANT</code> &rarr; <code>J-CORE</code></td><td class="num">2&times;600</td><td class="num">2,066</td><td>Ductile Iron PN10</td><td>Twin trunk supplying Zone 1 core and T-Z1 refill line</td></tr>
      <tr><td><code>M5-01</code></td><td><code>PLANT</code> &rarr; <code>BREAK-13DEC</code></td><td class="num">500</td><td class="num">3,090</td><td>Ductile Iron PN10</td><td>West highway trunk up to documented 13 December break node</td></tr>
      <tr><td><code>M5-02</code></td><td><code>BREAK-13DEC</code> &rarr; <code>T-RN</code></td><td class="num">500</td><td class="num">5,245</td><td>Ductile Iron PN10</td><td>Ring-road continuation feeding Hayy 3, Sphinx/National Univ., and T-RN</td></tr>
      <tr><td><code>H9-01</code></td><td><code>PLANT</code> &rarr; <code>T-RH</code></td><td class="num">900</td><td class="num">6,208</td><td>Ductile Iron PN10</td><td>Primary high-capacity trunk to Al-Rehab reservoir (Zone 3)</td></tr>
      <tr><td><code>FEED-01..11</code></td><td>Trunks/Tanks &rarr; 61 Areas</td><td class="num">200&ndash;400</td><td class="num">15,579</td><td>DI PN10 / PE100 PN16</td><td>11 radial physical feeders mapped to all 61 official areas</td></tr>
    </tbody>
  </table>
  <div class="table-caption">Table 3-4 Primary Transmission Trunks and Physical Feeder Summary</div>

  <h2>3.4 Geographic Network Maps</h2>
  <div class="figure-block">
    <img src="{map_nile_uri}" alt="New Assiut Water Network Overview with Nile Intake" />
    <div class="figure-caption">Figure 3-2 Regional Overview: Schematic East-Bank Nile Intake, 22 km DN800 Raw Main, and New Assiut City Plateau</div>
  </div>
  <div class="figure-block">
    <img src="{map_city_uri}" alt="New Assiut City Distribution Network Detail" />
    <div class="figure-caption">Figure 3-3 City Distribution Detail: Treatment Plant, Transmission Trunks (T1, M500, H900), 11 Feeders, 7 Tanks, and 5 PRVs</div>
  </div>

  <h2>3.5 Data Dictionary &amp; Master Assumptions</h2>
  <p>
    Every parameter used in simulation is classified strictly into <strong>Documented Design</strong> versus
    <strong>Declared Engineering Assumption</strong> (<code>ASSUMPTIONS.md</code>) so no unpublished estimate is ever
    misrepresented as a field measurement:
  </p>
  <table>
    <thead><tr><th style="width:24%;">Parameter</th><th style="width:24%;">Value</th><th style="width:16%;">Provenance</th><th style="width:36%;">Engineering Basis / Source</th></tr></thead>
    <tbody>
      <tr><td>Plant Capacity &amp; Population</td><td><code>405 L/s</code>; <code>85,344 pop</code>; <code>61 areas</code></td><td>Documented</td><td><code>design_v27-final.json</code> &amp; <code>real_areas.json</code></td></tr>
      <tr><td>Raw-Water Main Length</td><td><code>22 km</code>, DN800 mm</td><td>Documented</td><td>Chemonics / USAID Report (January 2013)</td></tr>
      <tr><td>Nile Intake Coordinates</td><td><code>(27.2107, 31.1891)</code>, 55 m</td><td>Schematic</td><td>East bank north of concrete bridge; exact GPS unpublished</td></tr>
      <tr><td>Pipe Break Rates</td><td>DI: <code>0.095</code> / PE: <code>0.007</code> /km/yr</td><td>Assumption</td><td>NRC Canada municipal water main break survey</td></tr>
      <tr><td>Repair &amp; Outage MTBF/MTTR</td><td>Pipe 6 h; Pump 4000/8 h; Plant 1500/5 h</td><td>Assumption</td><td>Standard municipal centrifugal &amp; utility maintenance ranges</td></tr>
      <tr><td>Demand Stochasticity</td><td>Daily SD <code>0.12</code>; Hourly &sigma; <code>0.10</code></td><td>Assumption</td><td>Lognormal diurnal noise around <code>kmax=1.30</code>, <code>kph=1.80</code></td></tr>
      <tr><td>Household Rooftop Tanks</td><td><code>4 h</code> mean demand, <code>65%</code> adoption, <code>+35%</code> refill</td><td>Assumption</td><td>Typical Egyptian urban rooftop storage (~33 L/capita)</td></tr>
      <tr><td>Emergency Tanker Fleet</td><td><code>4</code> trucks &times; <code>20 m&sup3;</code>, <code>25 km/h</code>, <code>2 h</code> cycle</td><td>Assumption</td><td>Civil-defense / municipal emergency water tanker dispatch</td></tr>
      <tr><td>3D Building Heights</td><td><code>6.0 m</code> uniform</td><td>Assumption</td><td>Microsoft ML Building Footprints (9,174 polygons) lack height tags</td></tr>
    </tbody>
  </table>
  <div class="table-caption">Table 3-5 Master Data Provenance &amp; Engineering Assumptions Registry</div>

  <div class="chapter-summary">
    <h4>Chapter 3 Summary</h4>
    <p style="margin:0;">
      This chapter documented the physical assets and data architecture of New Assiut City's water network, reconciling
      all 61 official areas, 3 pressure zones, 14,000 m&sup3; of active daily storage, N+1 pumping and generation assets,
      cartographic network maps, and the transparent boundary between documented design facts and declared assumptions.
    </p>
  </div>
</div>
"""


def build_chapter_4() -> str:
    return """
<!-- ==================== CHAPTER 4 ==================== -->
<div class="chapter-break">
  <h1 class="chapter-title"><span class="ch-num">4</span>Hydraulic, Stochastic &amp; Multi-Agent Simulation Methodology</h1>
  <p>
    This chapter details the computational architecture, governing hydraulic and stochastic equations, discrete-event
    simulation mechanics, multi-agent behavioural models, and smart tank/valve control algorithms implemented in
    <code>simulation/</code>.
  </p>

  <h2>4.1 End-to-End System Architecture</h2>
  <div class="figure-block">
    <svg viewBox="0 0 760 250" width="100%" style="max-width: 690px; border:1px solid #CBD5E1; border-radius:6px; background:#F8FAFC;">
      <text x="380" y="20" text-anchor="middle" font-size="11" font-weight="700" fill="#1B365D">End-to-End Hydraulic&ndash;Stochastic Digital Twin Architecture</text>

      <!-- Layer 1: Data -->
      <rect x="18" y="38" width="142" height="194" rx="6" fill="#EFF6FF" stroke="#1B365D" stroke-width="1.6"/>
      <text x="89" y="57" text-anchor="middle" font-size="9.2" font-weight="700" fill="#1B365D">1. Single Source of Truth</text>
      <rect x="28" y="68" width="122" height="36" rx="4" fill="#FFFFFF" stroke="#94A3B8"/>
      <text x="89" y="84" text-anchor="middle" font-size="8" font-weight="700" fill="#0F172A">design_v27-final.json</text>
      <text x="89" y="96" text-anchor="middle" font-size="7.2" fill="#475569">Tanks, Pumps, PRVs, Pipes</text>

      <rect x="28" y="114" width="122" height="36" rx="4" fill="#FFFFFF" stroke="#94A3B8"/>
      <text x="89" y="130" text-anchor="middle" font-size="8" font-weight="700" fill="#0F172A">real_areas.json</text>
      <text x="89" y="142" text-anchor="middle" font-size="7.2" fill="#475569">61 Areas, Polygons, Elev.</text>

      <rect x="28" y="160" width="122" height="60" rx="4" fill="#FFFFFF" stroke="#94A3B8"/>
      <text x="89" y="176" text-anchor="middle" font-size="8" font-weight="700" fill="#0F172A">Geospatial Base Layers</text>
      <text x="89" y="189" text-anchor="middle" font-size="7.2" fill="#475569">Esri 0.46 m / Sentinel-2</text>
      <text x="89" y="201" text-anchor="middle" font-size="7.2" fill="#475569">9,174 MS Buildings</text>
      <text x="89" y="213" text-anchor="middle" font-size="7.2" fill="#475569">3,288 OSM Road Ways</text>

      <!-- Arrow 1->2 -->
      <line x1="160" y1="135" x2="188" y2="135" stroke="#1B365D" stroke-width="2"/>
      <polygon points="188,135 181,131 181,139" fill="#1B365D"/>

      <!-- Layer 2: Simulation Core -->
      <rect x="188" y="38" width="248" height="194" rx="6" fill="#F0FDFA" stroke="#0E7490" stroke-width="1.6"/>
      <text x="312" y="57" text-anchor="middle" font-size="9.2" font-weight="700" fill="#0E7490">2. Python Authoritative Engine</text>

      <rect x="200" y="68" width="224" height="44" rx="4" fill="#FFFFFF" stroke="#0E7490"/>
      <text x="312" y="83" text-anchor="middle" font-size="8.2" font-weight="700" fill="#0F172A">WNTR / EPANET 2.2 PDD Hydraulics</text>
      <text x="312" y="96" text-anchor="middle" font-size="7.3" fill="#475569">61 junctions, 24h EPS, C=130, coupled pipe breaks</text>
      <text x="312" y="106" text-anchor="middle" font-size="7.1" fill="#0E7490">13 Dec DN500 deterministic replay (5h &amp; 12h)</text>

      <rect x="200" y="120" width="224" height="48" rx="4" fill="#FFFFFF" stroke="#0E7490"/>
      <text x="312" y="135" text-anchor="middle" font-size="8.2" font-weight="700" fill="#0F172A">SimPy Monte Carlo + Control Policies</text>
      <text x="312" y="148" text-anchor="middle" font-size="7.3" fill="#475569">SHA-256 independent streams, 720h warm-up, 8,760h yr</text>
      <text x="312" y="160" text-anchor="middle" font-size="7.1" fill="#0E7490">Elevation-first allocation &bull; Legacy / Hysteresis / Demand-Aware</text>

      <rect x="200" y="176" width="224" height="44" rx="4" fill="#FFFFFF" stroke="#E87722"/>
      <text x="312" y="191" text-anchor="middle" font-size="8.2" font-weight="700" fill="#9A3412">Behavioural Agent Layer (agents.py)</text>
      <text x="312" y="204" text-anchor="middle" font-size="7.3" fill="#475569">HH Rooftop Tanks (65%) &bull; 4 Water Tankers (20 m&sup3;)</text>
      <text x="312" y="214" text-anchor="middle" font-size="7.1" fill="#9A3412">M/M/c Repair Crews (Haversine 25 km/h travel)</text>

      <!-- Arrow 2->3 -->
      <line x1="436" y1="135" x2="464" y2="135" stroke="#0E7490" stroke-width="2"/>
      <polygon points="464,135 457,131 457,139" fill="#0E7490"/>

      <!-- Layer 3: Outputs & Web Twin -->
      <rect x="464" y="38" width="278" height="194" rx="6" fill="#FFF7ED" stroke="#E87722" stroke-width="1.6"/>
      <text x="603" y="57" text-anchor="middle" font-size="9.2" font-weight="700" fill="#C2410C">3. Interactive 3D/2D Web Digital Twin</text>

      <rect x="476" y="68" width="254" height="44" rx="4" fill="#FFFFFF" stroke="#CBD5E1"/>
      <text x="603" y="83" text-anchor="middle" font-size="8.2" font-weight="700" fill="#0F172A">Zod-Validated Artifacts + Browser TS Port</text>
      <text x="603" y="96" text-anchor="middle" font-size="7.3" fill="#475569">results.json, experiments.json, break_13dec.json</text>
      <text x="603" y="106" text-anchor="middle" font-size="7.1" fill="#0E7490">browserSim.ts enables live MC on GitHub Pages</text>

      <rect x="476" y="120" width="254" height="46" rx="4" fill="#FFFFFF" stroke="#CBD5E1"/>
      <text x="603" y="135" text-anchor="middle" font-size="8.2" font-weight="700" fill="#0F172A">MapLibre GL JS + Three.js 3D/2D Scene</text>
      <text x="603" y="148" text-anchor="middle" font-size="7.3" fill="#475569">3D Tanks, Pipes, 24 Tankers &amp; 288 Citizens</text>
      <text x="603" y="159" text-anchor="middle" font-size="7.1" fill="#475569">Web Worker projection (&lt;40 draw calls)</text>

      <rect x="476" y="174" width="254" height="46" rx="4" fill="#FFFFFF" stroke="#CBD5E1"/>
      <text x="603" y="189" text-anchor="middle" font-size="8.2" font-weight="700" fill="#0F172A">10-Section Engineering Dashboard &amp; QA</text>
      <text x="603" y="202" text-anchor="middle" font-size="7.3" fill="#475569">KPIs, 13 Dec Replay, 61 Areas, Control, A&ndash;J, CSV</text>
      <text x="603" y="213" text-anchor="middle" font-size="7.1" fill="#166534">34 Automated Tests + GitHub Actions CI/CD</text>
    </svg>
    <div class="figure-caption">Figure 4-1 End-to-End Architecture Linking Single-Source Design, Python Simulation Core, and 3D Web Twin</div>
  </div>

  <h2>4.2 Governing Mathematical Equations</h2>
  <p>
    Every physical and stochastic quantity reported in this documentation is governed by explicit analytical equations
    implemented in <code>simulation/epanet_hydraulics.py</code>, <code>simulation/model.py</code>, and
    <code>simulation/agents.py</code>.
  </p>

  <h3>1. Hazen&ndash;Williams Pipe Friction Head Loss</h3>
  <div class="eq-box">
    <div class="eq-math">
      <i>h<sub>f</sub></i> = 10.67 &middot;
      <span class="frac"><span class="top"><i>L</i> &middot; <i>Q</i><sup>1.852</sup></span><span class="bot"><i>C</i><sup>1.852</sup> &middot; <i>D</i><sup>4.8704</sup></span></span>
      &nbsp;&nbsp;&nbsp;(SI units: <i>Q</i> in m&sup3;/s, <i>D</i> &amp; <i>L</i> in m, <i>C</i> = 130)
    </div>
    <div class="eq-num">(4.1)</div>
  </div>

  <h3>2. EPANET 2.2 Pressure-Driven Demand (PDD)</h3>
  <p>
    Rather than assuming full demand delivery regardless of pressure (DDA), EPANET 2.2 PDD computes actual delivered
    demand <i>d<sub>i</sub></i> at node <i>i</i> as a continuous function of nodal pressure <i>P<sub>i</sub></i> between
    <em>P<sub>min</sub></em> = 0.0 m and <em>P<sub>req</sub></em> = 15.0 m (1.47 bar):
  </p>
  <div class="eq-box">
    <div class="eq-math">
      <i>d<sub>i</sub></i>(<i>P<sub>i</sub></i>) =
      &nbsp; 0 &nbsp;(<i>P<sub>i</sub></i> &le; <i>P<sub>min</sub></i>); &nbsp;&nbsp;
      <i>D<sub>i</sub></i> &middot; <span class="frac"><span class="top"><i>P<sub>i</sub></i> &minus; <i>P<sub>min</sub></i></span><span class="bot"><i>P<sub>req</sub></i> &minus; <i>P<sub>min</sub></i></span></span><sup>0.5</sup> &nbsp;(<i>P<sub>min</sub></i> &lt; <i>P<sub>i</sub></i> &lt; <i>P<sub>req</sub></i>); &nbsp;&nbsp;
      <i>D<sub>i</sub></i> &nbsp;(<i>P<sub>i</sub></i> &ge; <i>P<sub>req</sub></i>)
    </div>
    <div class="eq-num">(4.2)</div>
  </div>

  <h3>3. Parabolic Centrifugal Pump Characteristic Curve</h3>
  <p>
    Each of the five pump stations (<code>P-01</code>&ndash;<code>P-05</code>) is calibrated from its single design duty
    point (<i>Q<sub>d</sub></i>, <i>H<sub>d</sub></i>) with shutoff head <i>H</i><sub>0</sub> = 1.30 <i>H<sub>d</sub></i>:
  </p>
  <div class="eq-box">
    <div class="eq-math">
      <i>H</i>(<i>Q</i>) = <i>H</i><sub>0</sub> &minus; <i>a</i> &middot; <i>Q</i><sup>2</sup>, &nbsp;&nbsp;
      where &nbsp; <i>H</i><sub>0</sub> = 1.30 <i>H<sub>d</sub></i> &nbsp; and &nbsp;
      <i>a</i> = <span class="frac"><span class="top">0.30 <i>H<sub>d</sub></i></span><span class="bot"><i>Q<sub>d</sub></i><sup>2</sup></span></span>
    </div>
    <div class="eq-num">(4.3)</div>
  </div>

  <h3>4. Nodal Service Pressure &amp; Internal Allowance</h3>
  <div class="eq-box">
    <div class="eq-math">
      <i>P<sub>cust,i</sub></i>(<i>t</i>) = max&thinsp;(&thinsp;0, &nbsp;
      <span class="frac"><span class="top"><i>HGL<sub>zone</sub></i>(<i>t</i>) &minus; <i>h<sub>f,feeder</sub></i>(<i>t</i>) &minus; <i>z<sub>max,i</sub></i></span><span class="bot">10.197</span></span>
      &minus; &Delta;<i>P<sub>int</sub></i>&thinsp;), &nbsp;&nbsp; &Delta;<i>P<sub>int</sub></i> = 1.0 bar
    </div>
    <div class="eq-num">(4.4)</div>
  </div>

  <h3>5. Exact System Water Mass Conservation</h3>
  <div class="eq-box">
    <div class="eq-math">
      &Delta;<i>S</i>(<i>T</i>) = &sum;<sub><i>t</i>=1</sub><sup><i>T</i></sup> (<i>Q<sub>prod</sub></i>(<i>t</i>) &minus; <i>Q<sub>sup</sub></i>(<i>t</i>))&thinsp;&Delta;<i>t</i>,
      &nbsp;&nbsp;&nbsp;
      <i>Q<sub>sup</sub></i>(<i>t</i>) + <i>Q<sub>short</sub></i>(<i>t</i>) = <i>Q<sub>dem</sub></i>(<i>t</i>)
    </div>
    <div class="eq-num">(4.5)</div>
  </div>

  <h3>6. Stochastic Diurnal Demand &amp; Pipe-Break Poisson Arrival</h3>
  <div class="eq-box">
    <div class="eq-math">
      <i>Q<sub>dem</sub></i>(<i>t</i>) = <i>Q<sub>mean</sub></i> &middot; <i>f<sub>diurnal</sub></i>(<i>t</i> mod 24) &middot; <i>F<sub>day</sub></i> &middot; <i>&epsilon;<sub>hr</sub></i>,
      &nbsp;&nbsp;
      <i>&lambda;<sub>pipe,k</sub></i> = <i>r<sub>mat</sub></i> &middot; <i>L<sub>k</sub></i> &middot; <i>s<sub>break</sub></i>
    </div>
    <div class="eq-num">(4.6)</div>
  </div>

  <h3>7. Volumetric Reliability, Service Continuity &amp; 95% Student-<em>t</em> Confidence Interval</h3>
  <div class="eq-box">
    <div class="eq-math">
      <i>R<sub>vol</sub></i> = 1 &minus; <span class="frac"><span class="top">&sum; <i>Q<sub>short</sub></i>(<i>t</i>)</span><span class="bot">&sum; <i>Q<sub>dem</sub></i>(<i>t</i>)</span></span>,
      &nbsp;&nbsp;&nbsp;
      CI<sub>95%</sub> = <i>x&#772;</i> &plusmn; <i>t</i><sub>0.975, <i>n</i>&minus;1</sub> &middot; <span class="frac"><span class="top"><i>s</i></span><span class="bot">&radic;<i>n</i></span></span>
    </div>
    <div class="eq-num">(4.7)</div>
  </div>

  <h3>8. Multi-Server Repair Crew Queueing (Erlang-C, <em>M/M/c</em>)</h3>
  <div class="eq-box">
    <div class="eq-math">
      <i>&rho;</i> = <span class="frac"><span class="top"><i>&lambda;<sub>total</sub></i></span><span class="bot"><i>c</i> &middot; <i>&mu;</i></span></span> &lt; 1,
      &nbsp;&nbsp;&nbsp;
      <i>W<sub>q</sub></i> = <span class="frac"><span class="top"><i>P<sub>wait</sub></i>(<i>c</i>, <i>a</i>)</span><span class="bot"><i>c&mu;</i> &minus; <i>&lambda;<sub>total</sub></i></span></span>,
      &nbsp;&nbsp; <i>a</i> = <i>&lambda;<sub>total</sub></i> / <i>&mu;</i>
    </div>
    <div class="eq-num">(4.8)</div>
  </div>

  <h2>4.3 Independent SHA-256 RNG Streams &amp; Elevation-Aware Allocation</h2>
  <p>
    A common pitfall in discrete-event Monte Carlo experiments is <em>stream entanglement</em>: sharing a single random
    number generator across pipes, pumps, and demand causes toggling one failure mode to perturb the random draws of every
    other component. To guarantee <strong>true paired attribution</strong>, <code>simulation/model.py</code> hashes
    <code>(base_seed, stream_name)</code> via <strong>SHA-256</strong> to initialize isolated NumPy generators for
    <code>demand</code>, <code>plant</code>, every individual pump unit <code>pump:{group}:{unit}</code>, and every
    pipe segment <code>pipe:{id}</code>.
  </p>
  <p>
    Every annual run executes <strong>720 hours (30 days) of warm-up</strong> to stabilize tank storage distributions before
    resetting counters for the <strong>8,760-hour counted year</strong>. Whenever a feeder experiences a partial supply
    constraint, available flow is distributed across its downstream service areas in <strong>ascending order of maximum
    ground elevation (<code>elev_max</code>)</strong>&mdash;physically reflecting gravity hydraulics where lower-ground
    customers retain water while higher-elevation neighborhoods lose pressure first&mdash;with zero mass-balance leakage.
  </p>

  <h2>4.4 Behavioural Agent Layer &amp; Smart Control Policies</h2>
  <ul>
    <li><strong>Household Rooftop Storage Agents:</strong> 65% of residential areas hold rooftop tanks sized to 4 hours of
        mean demand (~33 L/capita). During outages, rooftop water buffers unmet demand; once pressurized service returns,
        households trigger a <strong>+35% refill surge</strong> until tanks recover.</li>
    <li><strong>Emergency Water Tanker Fleet:</strong> Four 20 m&sup3; tankers (2 h round-trip = 40 m&sup3;/h fleet capacity)
        dispatch from <code>PLANT</code> to residential areas suffering &ge;2 consecutive shortage hours, prioritized by
        population and unserved volume. Universities with private onsite storage tanks (Sphinx, Assiut National,
        Technological) are explicitly excluded from public tanker queues.</li>
    <li><strong>Repair Crew Dispatch (<code>simpy.PriorityResource</code>):</strong> Models 1&ndash;3 crews traveling at
        25 km/h (Haversine distance from <code>PLANT</code>) across four policies: <code>fcfs</code>,
        <code>priority</code> (trunks before feeders), <code>nearest</code>, and <code>severity</code> (highest downstream
        demand first).</li>
    <li><strong>Smart Tank &amp; Valve Control:</strong> Benchmarks <code>legacy</code> (tight 10% band, idle <code>T-Z1</code>),
        <code>hysteresis</code> (25% deadband = 750 m&sup3; on 3,000 m&sup3; tanks, 4 h min valve dwell, 2 h min pump
        run/stop, active <code>T-Z1</code> peak-shaving), and <code>demand_aware</code> (off-peak 00:00&ndash;06:00 night
        pre-fill + daytime deadband). All five PRVs modulate continuously with zero discrete cycling.</li>
  </ul>

  <div class="chapter-summary">
    <h4>Chapter 4 Summary</h4>
    <p style="margin:0;">
      This chapter presented the three-tier architecture and eight governing mathematical formulations uniting EPANET 2.2
      PDD hydraulics, SHA-256-isolated SimPy Monte Carlo simulation, elevation-aware allocation, multi-agent rooftop/tanker/crew
      behaviors, and hysteresis/demand-aware control strategies.
    </p>
  </div>
</div>
"""
