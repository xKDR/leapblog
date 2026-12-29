/* Shared content for the six mockups.
   Titles, authors, dates, descriptions and body text are the site's own
   (posts/2026/…). Three things are PROPOSALS and do not exist on the site yet:
   `vertical` (Law / Economics / Policy), `type` (Research, Data release, …)
   and `no` (a running article number). Reading time = words / 230. */
(function () {
  /* In the built pages every image is carried inside the file itself
     (window.LEAP_ASSETS, written by build.py), so a page still works when it
     is opened on its own, with no folder beside it. */
  const U = p => (window.LEAP_ASSETS || {})[p] || p;
  const A = [
    { id: 'renewable', no: 47, date: '2026-12-01', vertical: 'economics', type: 'Research note', mins: 3,
      title: 'How much renewable energy capacity does India have?',
      authors: ['Rounak Hande', 'Utkarsh Narain', 'Ajay Shah'],
      dek: 'CEA, satellite and project databases disagree on India’s solar and wind capacity. Here is how much, and why it matters.',
      topics: ['Energy', 'Measurement'] },
    { id: 'hansalpur', no: 46, date: '2026-11-23', vertical: 'economics', type: 'Research', mins: 23,
      title: 'The local economic effects of the Maruti Suzuki plant at Hansalpur',
      authors: ['Aditi Mascarenhas', 'Ayush Patnaik'],
      dek: 'Satellite imagery, nighttime lights and project data tell the story of how a million-car factory grew out of empty Gujarat farmland.',
      topics: ['Manufacturing', 'Economic geography'] },
    { id: 'frontier', no: 45, date: '2026-11-21', vertical: 'policy', type: 'Research', mins: 10, chart: true,
      title: 'Who owns frontier technologies?',
      authors: ['Mohd Shadab Danish', 'Megha Patnaik'],
      dek: 'Governments around the world are subsidising frontier technologies such as chips, computer hardware and software, and the systems used to train and run artificial intelligence.',
      topics: ['Innovation policy', 'Trade'] },
    { id: 'liquidity', no: 44, date: '2026-11-20', vertical: 'economics', type: 'Research', mins: 15, chart: true,
      title: 'Concentration in the market liquidity of Indian equities',
      authors: ['Hasita Pattipaty', 'Atibhi Sharma', 'Susan Thomas'],
      dek: 'Indian equity markets are some of the most active in the world today.',
      topics: ['Equity', 'Derivatives'] },
    { id: 'parks', no: 43, date: '2026-11-18', vertical: 'policy', type: 'Essay', mins: 27,
      title: 'Financing better public parks in Indian cities',
      authors: ['Anirudh Burman'],
      dek: 'What New York and London can teach Indian cities about paying for park maintenance without charging for entry.',
      topics: ['Public finance', 'Cities'] },
    { id: 'land', no: 42, date: '2026-11-11', vertical: 'policy', type: 'Book review', mins: 7,
      title: 'Saul Kriger Wilson, “The Origins of Land Finance”: a review',
      authors: ['Anirudh Burman'],
      dek: 'Indian public bodies use several distinct land-related instruments for generating revenues from land-use.',
      topics: ['Public finance', 'Urban reforms'] },
    { id: 'arbitrators', no: 41, date: '2026-11-03', vertical: 'law', type: 'Research note', mins: 4,
      title: 'How courts choose arbitrators',
      authors: ['Animesh Bordoloi', 'Prashant Narang'],
      dek: 'A court hearing an application under section 11 of the Arbitration and Conciliation Act 1996 must answer two questions. Should an arbitrator be appointed? If so, who should it be?',
      topics: ['Legal system', 'Court reforms'] },
    { id: 'district', no: 40, date: '2026-10-22', vertical: 'economics', type: 'Data release', mins: 11, chart: true,
      title: 'A district-level dataset of building volume and nighttime lights',
      authors: ['Ayush Patnaik', 'Kapilan Mahalingam'],
      dek: 'How fast is Pune growing, compared with Nagpur? Is Coimbatore catching up with Chennai? In India, these simple questions are surprisingly hard to answer.',
      topics: ['Statistical system', 'Geography'] },
    { id: 'itproc', no: 39, date: '2026-10-21', vertical: 'law', type: 'Policy note', mins: 4,
      title: 'Better public procurement for IT in India',
      authors: ['Ashok Pal Singh', 'Karthik Suresh', 'Susan Thomas'],
      dek: 'Information technologies are now ubiquitous in government. The Government of India has more than tripled its expenditure in real terms on large-scale “mission mode projects” over the last fifteen years.',
      topics: ['Public administration', 'Legal framework'] },
    { id: 'drugs', no: 38, date: '2026-10-20', vertical: 'policy', type: 'Research', mins: 10, chart: true,
      title: 'Spending as planned: efficiency of drug procurement in Tamil Nadu',
      authors: ['Pavithra Manivannan', 'Aakriti Narang', 'Susan Thomas'],
      dek: 'A robust public financial management system ensures that resources allocated in the budget are deployed as planned.',
      topics: ['Public finance', 'Health policy'] }
  ];

  const MONTHS = ['January','February','March','April','May','June','July','August','September','October','November','December'];
  const V = { law: 'Law', economics: 'Economics', policy: 'Policy' };

  const L = {
    articles: A,
    get: id => A.find(a => a.id === id),
    V,
    img: a => U(`img/${a.id}.jpg`),
    sq: a => U(`img/${a.id}-sq.jpg`),
    chart: a => a.chart ? U(`img/chart-${a.id}.jpg`) : (a.id === 'hansalpur' ? U('img/fig-decay.jpg') : null),
    logo: U('logo/leap-logo.svg'),
    logoWhite: U('logo/leap-logo-white.svg'),
    mark: U('logo/leap-logomark.svg'),
    markInk: U('logo/leap-mark-ink.svg'),
    by(a, max) {
      const n = a.authors;
      if (max && n.length > max) return n[0] + ' et al.';
      if (n.length === 1) return n[0];
      return n.slice(0, -1).join(', ') + ' and ' + n[n.length - 1];
    },
    date(a, style) {
      const [y, m, d] = a.date.split('-').map(Number);
      if (style === 'short') return `${d} ${MONTHS[m - 1].slice(0, 3)} ${y}`;
      if (style === 'num') return `${String(d).padStart(2, '0')}.${String(m).padStart(2, '0')}.${y}`;
      return `${d} ${MONTHS[m - 1]} ${y}`;
    },
    announcement: {
      title: 'Call for Papers: Cross-Border Flows and Frictions in India',
      text: 'XKDR Forum invites submissions for its upcoming conference on “Cross-Border Flows and Frictions in India”.',
      date: '03–05 July 2026', venue: 'Goa, India', mode: 'In-person'
    },
    strap: 'A place for original work in law, economics and policy.',
    about: 'Articles here are novel, and reflect curiosity about the world with an interest in building the Republic.',

    /* ---- Article view: the Hansalpur piece (text is the article's own) ---- */
    abstract: 'What does $3.1 billion of deployed capital actually look like? Using high-resolution satellite imagery, nighttime lights and project-level CMIE CapEx data, we watch Maruti Suzuki’s Hansalpur complex grow out of rain-fed farmland into a plant producing a car every 31.5 seconds, and measure how far its economic spillover reaches.',
    cite: 'Mascarenhas, Aditi, and Ayush Patnaik. 2026. “The Local Economic Effects of the Maruti Suzuki Plant at Hansalpur.” <i>The Leap Journal</i>, November. https://blog.theleapjournal.org/posts/2026/11/let-there-be-light-hansalpur/',
    sections: ['Introduction', 'How a mega-factory was built', 'A large plant by world standards', 'Suppliers settled in four rings around the plant', 'Nighttime lights show a spillover concentrated within four kilometres', 'With a little help from my friends: what the state did', 'Conclusion', 'References'],
    facts: [
      ['Rs.283.7 bn', 'cumulative outlay across nine projects, 2015 to 2026 (about $3.1 billion)'],
      ['1 million', 'cars a year at full capacity: one every 31.5 seconds'],
      ['4 km', 'the distance within which the rise in nighttime lights is concentrated']
    ],
    quote: 'Instead of reading a report that Rs.283.7 billion was spent, we can watch farmland become a million-car export machine, and watch a halo of light grow around it.',

    /* body({numbered:true}) → standard article body; each direction styles
       .lede, p, h2, .num, figure.fig, figcaption, blockquote.pull            */
    body(o = {}) {
      const h = (n, t) => `<h2>${o.numbered ? `<span class="num">${n}</span>` : ''}${t}</h2>`;
      const fig = (src, n, cap) => `<figure class="fig"><img src="${U(src)}" alt=""><figcaption><b>Figure ${n}.</b> ${cap}</figcaption></figure>`;
      return `
<p class="lede">India has long sought to build complex manufacturing at scale. Economists usually study investment through abstract aggregates. Investment expenditure. Installed manufacturing capacity. While these are useful and important, the bare numbers do not tell us the whole story. And the whole story is a whole lot more interesting.</p>
<p>In this article, we study one investment on the ground: the Maruti Suzuki car plant at Hansalpur, Gujarat. We trace its economic spillover across the land and towns around it.</p>
<p>The plant is amongst the largest private manufacturing projects in India by cost in the <a href="#article">CMIE Capex</a> database. It has a cumulative outlay of Rs.283.7 billion (about $3.1 billion at Rs.92 to the dollar) across nine projects between 2015 and 2026. As of 2026, it has a production capacity of 1 million cars a year (at 24/7 operation, that is a car every 31.5 seconds).</p>
<p>Numbers like these are hard to picture. What does $3.1 billion of deployed capital actually look like on the ground? How does it reshape the earth? And how far from the plant does the economic spillover reach? This calls for an exercise in economic history and economic geography.</p>
${h(2, 'How a mega-factory was built')}
<p>Between the farmland and the finished complex in Figure 1, Hansalpur went up over eleven years. Matching CMIE Capex project records against the satellite frames shows four clear breaks in what was built on the ground (<a href="#article">Figure 2</a>). In the <i>Groundwork</i> period (2008–2014), satellite frames show only flat, rain-fed farmland, even as the state and Suzuki signed the land agreement and notified an investment region.</p>
${fig('img/fig-timeline.jpg', 2, 'The buildout of the Hansalpur complex across the four periods, 2008–2026: Rs.283.7 billion (about $3.1 billion) across nine CMIE Capex projects.')}
${o.quote === false ? '' : `<blockquote class="pull">${L.quote}</blockquote>`}
${h(5, 'Nighttime lights show a spillover concentrated within four kilometres')}
<p>Satellites record the light that reaches them at night from street lamps, homes, highways, and factories, and because brighter places tend to be richer and faster-growing, this light can stand in for economic activity where no other data exist (Henderson et al. 2012).</p>
<p>The spillover is intense but concentrated. Between 2014 and 2023, mean radiance rose by 23.3 nW/cm²/sr in the first kilometre from the plant, 13.1 in the second, 5.5 in the third, and 2.3 in the fourth. Beyond 7 km, the gain settles around 0.5, the level of ordinary highway and village electrification.</p>
${fig('img/fig-decay.jpg', 10, 'The distance decay curve: the radiance each 1 km band gained between 2014 and 2023, against distance from the plant. Source: NOAA VIIRS nighttime lights.')}
<p>This steep decay matches what economists find elsewhere: the benefits of proximity fall off sharply over the first few miles, then much more slowly (Rosenthal and Strange 2003).</p>`;
    }
  };
  window.LEAP = L;
})();
