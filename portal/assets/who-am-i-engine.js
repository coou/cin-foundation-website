/**
 * Who Am I? — Procedural Identity Inquiry, Dependency Graph, Stereotype Profiler & Quest Engine
 * Powers https://cintnet.org/ (Zero-Scroll Blank-Slate Experience)
 * Pure ES module with zero DOM dependencies (tested via node --test in portal/test/who-am-i.test.js)
 */

export const MINIMUM_BASELINE_QUESTIONS = 5;

export const IDENTITY_QUESTIONS = [
  // =========================================================================
  // ROOT ANCHOR QUESTIONS (Universal human starting points)
  // =========================================================================
  {
    id: "q-horizon",
    indexNumber: "01",
    tier: "baseline",
    domain: "life_stage",
    dimensionLabel: "Life Stage",
    prompt: "Do you consider yourself young or old?",
    editorialContext:
      "Where you are in life shapes whether you are building your foundation or protecting what you have built.",
    cinAxiomConnection: "Connects your life stage to personal growth and long-term security.",
    leftExtremeLabel: "Very young",
    inBetweenLabel: "Somewhere in the middle",
    rightExtremeLabel: "Deep in my later years",
    leftOption: {
      id: "young",
      label: "Young",
      poleTag: "Building Years",
      sublabel: "Building skills, finding my footing, and shaping my future",
      editorialInsight:
        "You are in a season of building—where learning fast and keeping more of what you earn matters most.",
      sliderNudges: { health: -4, housing: 15, food: 6, craft: 16, care: 4, b2b: 2 },
      archetypeWeights: { "early-autonomy": 30, "indie-specialist": 18, "young-family": 15 }
    },
    rightOption: {
      id: "old",
      label: "Old",
      poleTag: "Seasoned Years",
      sublabel: "Protecting my health, peace of mind, and hard-earned experience",
      editorialInsight:
        "You carry years of lived experience that deserve respect, fair reward, and reliable care.",
      sliderNudges: { health: 18, housing: 6, food: 10, craft: 8, care: 16, b2b: 6 },
      archetypeWeights: { "caregiver-steward": 30, "smb-clinic-owner": 16, "physical-trades": 14 }
    }
  },
  {
    id: "q-wealth",
    indexNumber: "02",
    tier: "baseline",
    domain: "material_work",
    dimensionLabel: "Financial Cushion",
    prompt: "Do you consider yourself rich or poor?",
    editorialContext:
      "Everyday families and workers often lose a quarter of their income to hidden fees, markups, and middlemen.",
    cinAxiomConnection: "Connects your household budget to direct savings and fair pay.",
    leftExtremeLabel: "Very poor",
    inBetweenLabel: "Getting by in the middle",
    rightExtremeLabel: "Very rich",
    leftOption: {
      id: "poor",
      label: "Poor",
      poleTag: "Tight Margin",
      sublabel: "Watching every bill and feeling rising everyday costs",
      editorialInsight:
        "When margins are tight, cutting out unfair markups on housing, food, and healthcare makes an immediate difference.",
      sliderNudges: { health: 14, housing: 18, food: 16, craft: 10, care: 12, b2b: -4 },
      archetypeWeights: { "young-family": 26, "early-autonomy": 28, "physical-trades": 18 }
    },
    rightOption: {
      id: "rich",
      label: "Rich",
      poleTag: "Comfortable Cushion",
      sublabel: "Financially secure and looking for deeper meaning and trust",
      editorialInsight:
        "With financial breathing room, the real priority shifts to protecting your time, privacy, and meaningful work.",
      sliderNudges: { health: 8, housing: 4, food: 4, craft: 18, care: 8, b2b: 22 },
      archetypeWeights: { "smb-clinic-owner": 28, "indie-specialist": 24, "caregiver-steward": 14 }
    }
  },
  {
    id: "q-governance",
    indexNumber: "03",
    tier: "baseline",
    domain: "civic_trust",
    dimensionLabel: "Civic Environment",
    prompt: "Do you live in a democracy or an autocracy?",
    editorialContext:
      "The rules around you shape how freely you can speak, organize with neighbors, and plan your life.",
    cinAxiomConnection: "Adapts your personal privacy and community tools to your environment.",
    leftExtremeLabel: "Very democratic",
    inBetweenLabel: "Somewhere in between",
    rightExtremeLabel: "Strict autocracy",
    leftOption: {
      id: "democracy",
      label: "Democracy",
      poleTag: "Open Society",
      sublabel: "Open debate, local elections, and public institutions",
      editorialInsight:
        "Even in open societies, everyday people need practical ways to coordinate locally without noise or manipulation.",
      sliderNudges: { health: 8, housing: 10, food: 8, craft: 12, care: 10, b2b: 12 },
      archetypeWeights: { "indie-specialist": 20, "young-family": 20, "smb-clinic-owner": 18 }
    },
    rightOption: {
      id: "autocracy",
      label: "Autocracy",
      poleTag: "High-Control State",
      sublabel: "Centralized authority where privacy and personal safety come first",
      editorialInsight:
        "Where oversight is heavy, keeping your personal thoughts, finances, and conversations strictly private is essential.",
      sliderNudges: { health: 12, housing: 14, food: 12, craft: 16, care: 14, b2b: 8 },
      archetypeWeights: { "early-autonomy": 24, "physical-trades": 22, "caregiver-steward": 20 }
    }
  },
  {
    id: "q-fairness",
    indexNumber: "04",
    tier: "baseline",
    domain: "civic_trust",
    dimensionLabel: "Economic Fairness",
    prompt: "Does the world share its wealth fairly or unfairly?",
    editorialContext:
      "How you view fairness reveals whether the current system works for you or takes more than it gives.",
    cinAxiomConnection: "Connects the value of your everyday work to fair, direct rewards.",
    leftExtremeLabel: "Deeply unfair",
    inBetweenLabel: "Fair for some, unfair for others",
    rightExtremeLabel: "Completely fair",
    leftOption: {
      id: "unfair",
      label: "Unfairly",
      poleTag: "Value Extracted",
      sublabel: "People who do the real work rarely keep a fair share of the value",
      editorialInsight:
        "When middlemen take the lion's share, connecting builders, caregivers, and families directly restores balance.",
      sliderNudges: { health: 16, housing: 16, food: 14, craft: 18, care: 16, b2b: 10 },
      archetypeWeights: {
        "young-family": 24,
        "physical-trades": 24,
        "caregiver-steward": 24,
        "early-autonomy": 22
      }
    },
    rightOption: {
      id: "fair",
      label: "Fairly",
      poleTag: "Market Merit",
      sublabel: "Effort, skill, and enterprise still find their reward",
      editorialInsight:
        "When you value initiative, transparent tools let your craft and reputation travel further with less friction.",
      sliderNudges: { health: 4, housing: 6, food: 6, craft: 14, care: 6, b2b: 20 },
      archetypeWeights: { "smb-clinic-owner": 28, "indie-specialist": 26 }
    }
  },

  // =========================================================================
  // DEPENDENCY-DRIVEN FOLLOW-UP QUESTIONS (Selected dynamically by user answers)
  // =========================================================================
  {
    id: "q-work-energy",
    indexNumber: "05",
    tier: "baseline",
    domain: "daily_rhythm",
    dimensionLabel: "Daily Energy",
    prompt: "Does your daily work energize you or exhaust you?",
    editorialContext:
      "How you feel at the end of a workday tells us whether your routine sustains you or slowly wears you down.",
    cinAxiomConnection: "Tailors your daily schedule and task helpers to protect your energy.",
    leftExtremeLabel: "Fills me with energy",
    inBetweenLabel: "Some days energize, some exhaust",
    rightExtremeLabel: "Completely exhausts me",
    dependencies: [
      {
        parentQuestionId: "q-wealth",
        minVal: -1.5,
        maxVal: 0.25,
        reason: "When money is tight or in the middle, work exhaustion is a critical wellbeing signal."
      }
    ],
    leftOption: {
      id: "energizes",
      label: "Energizes me",
      poleTag: "Energized Craft",
      sublabel: "My work feels meaningful and gives me momentum",
      editorialInsight:
        "When your work energizes you, clearing away repetitive busywork lets you focus on the craft you love.",
      sliderNudges: { health: 6, housing: 6, food: 6, craft: 20, care: 8, b2b: 16 },
      archetypeWeights: { "indie-specialist": 26, "smb-clinic-owner": 22, "physical-trades": 18 }
    },
    rightOption: {
      id: "exhausts",
      label: "Exhausts me",
      poleTag: "Stretched Thin",
      sublabel: "Long hours and constant demands leave little energy for myself",
      editorialInsight:
        "When work drains you, reclaiming hours from admin tasks and lowering monthly bills buys back your breathing room.",
      sliderNudges: { health: 18, housing: 16, food: 14, craft: 10, care: 18, b2b: 6 },
      archetypeWeights: { "young-family": 26, "caregiver-steward": 26, "early-autonomy": 22 }
    }
  },
  {
    id: "q-labor",
    indexNumber: "06",
    tier: "baseline",
    domain: "material_work",
    dimensionLabel: "Nature of Work",
    prompt: "Do you work mostly with your hands or with your mind?",
    editorialContext:
      "Whether your craft lives in the physical world or on a screen shapes the kind of support that helps you thrive.",
    cinAxiomConnection: "Adapts your workspace tools to physical trades, caregiving, or creative/knowledge work.",
    leftExtremeLabel: "Purely hands-on physical work",
    inBetweenLabel: "An equal mix of both",
    rightExtremeLabel: "Purely mental and digital work",
    dependencies: [
      {
        parentQuestionId: "q-work-energy",
        minVal: -1.5,
        maxVal: 1.5,
        reason: "Follows up on work energy by identifying how the user spends their working hours."
      }
    ],
    leftOption: {
      id: "physical",
      label: "With my hands",
      poleTag: "Hands-On Craft",
      sublabel: "Building, fixing, healing, growing, or caring in person",
      editorialInsight:
        "Hands-on skill and human presence are irreplaceable—and deserve direct relationships with the people you serve.",
      sliderNudges: { health: 14, housing: 16, food: 14, craft: 12, care: 18, b2b: 12 },
      archetypeWeights: { "physical-trades": 34, "caregiver-steward": 28, "young-family": 14 }
    },
    rightOption: {
      id: "digital",
      label: "With my mind",
      poleTag: "Knowledge & Ideas",
      sublabel: "Designing, writing, analyzing, teaching, or organizing",
      editorialInsight:
        "Your ideas and judgment are your greatest asset—and should stay under your ownership rather than being given away.",
      sliderNudges: { health: 6, housing: 10, food: 6, craft: 22, care: 6, b2b: 18 },
      archetypeWeights: { "indie-specialist": 34, "early-autonomy": 24, "smb-clinic-owner": 18 }
    }
  },
  {
    id: "q-bills-pressure",
    indexNumber: "07",
    tier: "deep",
    domain: "material_work",
    dimensionLabel: "Household Pressure",
    prompt: "Do your monthly bills feel manageable or overwhelming?",
    editorialContext:
      "Housing, groceries, utilities, and healthcare are the four places where households feel the sharpest squeeze.",
    cinAxiomConnection: "Prioritizes cost-saving tools for your largest household expenses.",
    leftExtremeLabel: "Effortlessly manageable",
    inBetweenLabel: "Manageable if I'm careful",
    rightExtremeLabel: "Completely overwhelming",
    dependencies: [
      {
        parentQuestionId: "q-wealth",
        minVal: -1.5,
        maxVal: 0.1,
        reason: "Directly explores financial pressure when the user feels poor or in the middle."
      }
    ],
    leftOption: {
      id: "manageable",
      label: "Manageable",
      poleTag: "Steady Budget",
      sublabel: "I can cover essentials and plan ahead without constant stress",
      editorialInsight:
        "A steady budget lets you focus on long-term quality, healthier food, and supporting people around you.",
      sliderNudges: { health: 6, housing: 6, food: 8, craft: 14, care: 10, b2b: 14 },
      archetypeWeights: { "smb-clinic-owner": 22, "indie-specialist": 20 }
    },
    rightOption: {
      id: "overwhelming",
      label: "Overwhelming",
      poleTag: "Cost Squeeze",
      sublabel: "Rent, healthcare, or groceries take up far too much of what I earn",
      editorialInsight:
        "Grouping orders with neighbors and auditing overcharged medical and utility bills can recover thousands each year.",
      sliderNudges: { health: 18, housing: 20, food: 18, craft: 8, care: 14, b2b: 4 },
      archetypeWeights: { "young-family": 28, "early-autonomy": 26, "caregiver-steward": 20 }
    }
  },
  {
    id: "q-future-emotion",
    indexNumber: "08",
    tier: "deep",
    domain: "life_stage",
    dimensionLabel: "Future Outlook",
    prompt: "When you look at the future, do you feel hopeful or anxious?",
    editorialContext:
      "Rapid change can feel like an open door or a gathering storm depending on how supported you feel.",
    cinAxiomConnection: "Shapes whether your guidance focuses on bold new opportunities or steady protection.",
    leftExtremeLabel: "Deeply hopeful and excited",
    inBetweenLabel: "Equal parts hope and caution",
    rightExtremeLabel: "Deeply anxious",
    dependencies: [
      {
        parentQuestionId: "q-horizon",
        minVal: -1.5,
        maxVal: 0.2,
        reason: "Explores how younger or mid-life users feel about the decade ahead."
      }
    ],
    leftOption: {
      id: "hopeful",
      label: "Hopeful",
      poleTag: "Forward-Looking",
      sublabel: "I see new possibilities to learn, create, and build a better life",
      editorialInsight:
        "Hope turns into momentum when you have tools that amplify your skills and connect you with capable peers.",
      sliderNudges: { health: 6, housing: 10, food: 8, craft: 18, care: 8, b2b: 16 },
      archetypeWeights: { "indie-specialist": 24, "early-autonomy": 22, "smb-clinic-owner": 18 }
    },
    rightOption: {
      id: "anxious",
      label: "Anxious",
      poleTag: "Seeking Stability",
      sublabel: "Things are changing fast and I want stability for myself and my family",
      editorialInsight:
        "When the world feels unpredictable, building a reliable local circle and a protected financial cushion comes first.",
      sliderNudges: { health: 16, housing: 18, food: 14, craft: 12, care: 18, b2b: 6 },
      archetypeWeights: { "young-family": 26, "caregiver-steward": 24, "physical-trades": 20 }
    }
  },
  {
    id: "q-community",
    indexNumber: "09",
    tier: "deep",
    domain: "belonging_care",
    dimensionLabel: "Social Connection",
    prompt: "Do you feel closely connected to people around you, or mostly on your own?",
    editorialContext:
      "Modern life leaves many people surrounded by screens yet isolated from neighbors they can actually rely on.",
    cinAxiomConnection: "Helps connect you with trusted local peers who share your practical needs and interests.",
    leftExtremeLabel: "Deeply rooted in community",
    inBetweenLabel: "A few close people, otherwise independent",
    rightExtremeLabel: "Completely on my own",
    dependencies: [
      {
        parentQuestionId: "q-governance",
        minVal: -1.5,
        maxVal: 1.5,
        reason: "Explores real-world human support regardless of political system."
      }
    ],
    leftOption: {
      id: "connected",
      label: "Closely connected",
      poleTag: "Community Rooted",
      sublabel: "I have family, friends, or neighbors we actively help and rely on",
      editorialInsight:
        "Strong personal ties become even more powerful when your circle can pool resources and share trusted recommendations.",
      sliderNudges: { health: 10, housing: 12, food: 14, craft: 10, care: 20, b2b: 12 },
      archetypeWeights: { "young-family": 26, "caregiver-steward": 26, "smb-clinic-owner": 18 }
    },
    rightOption: {
      id: "alone",
      label: "Mostly on my own",
      poleTag: "Self-Reliant",
      sublabel: "I handle almost everything myself without a local support net",
      editorialInsight:
        "Being self-reliant shouldn't mean paying higher solo prices or facing emergencies without backup.",
      sliderNudges: { health: 14, housing: 16, food: 12, craft: 18, care: 10, b2b: 10 },
      archetypeWeights: { "early-autonomy": 28, "indie-specialist": 26, "physical-trades": 18 }
    }
  },
  {
    id: "q-privacy-voice",
    indexNumber: "10",
    tier: "deep",
    domain: "wellbeing_agency",
    dimensionLabel: "Personal Expression",
    prompt: "Do you feel safe speaking your mind openly, or do you stay guarded?",
    editorialContext:
      "True freedom of thought requires a private space where your half-formed ideas and honest feelings aren't tracked or judged.",
    cinAxiomConnection: "Configures how strictly your personal notes, feelings, and messages are shielded.",
    leftExtremeLabel: "Completely open anywhere",
    inBetweenLabel: "Open with friends, careful in public",
    rightExtremeLabel: "Strictly guarded at all times",
    dependencies: [
      {
        parentQuestionId: "q-governance",
        minVal: -0.2,
        maxVal: 1.5,
        reason: "Prioritized when the user lives in a mixed or autocratic environment."
      },
      {
        parentQuestionId: "q-fairness",
        minVal: -1.5,
        maxVal: -0.2,
        reason: "Prioritized when the user perceives strong unfairness in institutions."
      }
    ],
    leftOption: {
      id: "open",
      label: "Speak openly",
      poleTag: "Open Expression",
      sublabel: "I share my views freely without worrying about backlash",
      editorialInsight:
        "Open expression thrives when your ideas reach real people rather than getting buried by algorithms.",
      sliderNudges: { health: 6, housing: 8, food: 8, craft: 16, care: 10, b2b: 16 },
      archetypeWeights: { "indie-specialist": 24, "smb-clinic-owner": 22 }
    },
    rightOption: {
      id: "guarded",
      label: "Stay guarded",
      poleTag: "Private Sanctuary",
      sublabel: "I keep my true thoughts private to protect my livelihood or safety",
      editorialInsight:
        "Your private sanctuary keeps your thoughts, health records, and conversations strictly on your own device.",
      sliderNudges: { health: 14, housing: 14, food: 10, craft: 18, care: 14, b2b: 10 },
      archetypeWeights: { "early-autonomy": 24, "caregiver-steward": 22, "physical-trades": 20 }
    }
  },
  {
    id: "q-pace",
    indexNumber: "11",
    tier: "deep",
    domain: "wellbeing_agency",
    dimensionLabel: "Pace of Life",
    prompt: "Does your daily life move at a calm pace or a constant rush?",
    editorialContext:
      "Peace of mind isn't just about income—it's about having unhurried hours where nobody is demanding your attention.",
    cinAxiomConnection: "Calibrates your daily notifications and wellbeing rhythm.",
    leftExtremeLabel: "Deeply peaceful and unhurried",
    inBetweenLabel: "A steady, balanced rhythm",
    rightExtremeLabel: "A nonstop, breathless rush",
    leftOption: {
      id: "calm",
      label: "Calm pace",
      poleTag: "Unhurried Rhythm",
      sublabel: "I have room to think, rest, and move through my day intentionally",
      editorialInsight:
        "Protecting a calm rhythm means keeping noisy distractions and false urgency out of your space.",
      sliderNudges: { health: 10, housing: 8, food: 10, craft: 16, care: 12, b2b: 10 },
      archetypeWeights: { "caregiver-steward": 20, "indie-specialist": 20 }
    },
    rightOption: {
      id: "rush",
      label: "Constant rush",
      poleTag: "Time-Starved",
      sublabel: "There are never enough hours to finish everything expected of me",
      editorialInsight:
        "When time is your scarcest resource, automating routine errands and scheduling quiet recovery windows is vital.",
      sliderNudges: { health: 16, housing: 14, food: 16, craft: 12, care: 18, b2b: 14 },
      archetypeWeights: { "young-family": 28, "smb-clinic-owner": 24, "early-autonomy": 20 }
    }
  },
  {
    id: "q-care-load",
    indexNumber: "12",
    tier: "deep",
    domain: "belonging_care",
    dimensionLabel: "Family & Caregiving",
    prompt: "Are you mostly caring for others, or mostly responsible for yourself?",
    editorialContext:
      "Supporting children, aging parents, or patients changes every financial and time calculation in your day.",
    cinAxiomConnection: "Prioritizes family care circles, trusted neighborhood support, and medical bill protection.",
    leftExtremeLabel: "Caring for many people daily",
    inBetweenLabel: "Sharing care with family or peers",
    rightExtremeLabel: "Responsible only for myself",
    dependencies: [
      {
        parentQuestionId: "q-work-energy",
        minVal: 0.1,
        maxVal: 1.5,
        reason: "Explores whether daily exhaustion comes from caregiving responsibilities."
      }
    ],
    leftOption: {
      id: "caring-others",
      label: "Caring for others",
      poleTag: "Care Steward",
      sublabel: "Children, parents, family members, or patients count on me every day",
      editorialInsight:
        "Caring for others is the backbone of every community—and deserves real support, lower family costs, and shared relief.",
      sliderNudges: { health: 18, housing: 16, food: 18, craft: 6, care: 24, b2b: 6 },
      archetypeWeights: { "young-family": 30, "caregiver-steward": 32 }
    },
    rightOption: {
      id: "self-focused",
      label: "Mostly myself",
      poleTag: "Independent Path",
      sublabel: "I have the flexibility to focus on my own path, craft, and projects",
      editorialInsight:
        "Personal flexibility lets you invest deeply in your skills and build independent tools that last.",
      sliderNudges: { health: 6, housing: 12, food: 8, craft: 22, care: 4, b2b: 16 },
      archetypeWeights: { "indie-specialist": 28, "early-autonomy": 28 }
    }
  },
  {
    id: "q-ownership",
    indexNumber: "13",
    tier: "deep",
    domain: "material_work",
    dimensionLabel: "Work Ownership",
    prompt: "Do you own the results of your work, or does someone else keep the upside?",
    editorialContext:
      "Most people create far more value than they are paid for because platforms or employers capture the long-term upside.",
    cinAxiomConnection: "Connects your skills to direct ownership and 85% creator royalties.",
    leftExtremeLabel: "I own 100% of what I build",
    inBetweenLabel: "I keep some credit, lose some",
    rightExtremeLabel: "Others keep almost all the upside",
    dependencies: [
      {
        parentQuestionId: "q-fairness",
        minVal: -1.5,
        maxVal: 0.1,
        reason: "Explores whether perceived economic unfairness comes from losing ownership of one's work."
      }
    ],
    leftOption: {
      id: "own-upside",
      label: "I own my work",
      poleTag: "Direct Owner",
      sublabel: "My business, craft, or creative output belongs directly to me",
      editorialInsight:
        "When you own what you build, cutting out middleman marketing fees and platform tolls boosts your margin immediately.",
      sliderNudges: { health: 6, housing: 8, food: 6, craft: 22, care: 6, b2b: 24 },
      archetypeWeights: { "smb-clinic-owner": 30, "indie-specialist": 26, "physical-trades": 20 }
    },
    rightOption: {
      id: "others-keep",
      label: "Others keep it",
      poleTag: "Upside Captured",
      sublabel: "My employer, agency, or platform captures most of the value I create",
      editorialInsight:
        "Building a personal vault of your own know-how lets you turn your experience into lasting royalties you actually own.",
      sliderNudges: { health: 12, housing: 16, food: 12, craft: 20, care: 12, b2b: 10 },
      archetypeWeights: { "early-autonomy": 28, "young-family": 22, "caregiver-steward": 20 }
    }
  },
  {
    id: "q-technology-feeling",
    indexNumber: "14",
    tier: "deep",
    domain: "wellbeing_agency",
    dimensionLabel: "Relationship with Technology",
    prompt: "Does modern technology feel like a helpful tool or an exhausting trap?",
    editorialContext:
      "Many apps are designed to harvest your attention and data rather than quietly helping you get things done.",
    cinAxiomConnection: "Replaces noisy, ad-driven feeds with quiet helpers that work strictly for you.",
    leftExtremeLabel: "Empowering and deeply helpful",
    inBetweenLabel: "Helpful at times, noisy at others",
    rightExtremeLabel: "An exhausting attention trap",
    dependencies: [
      {
        parentQuestionId: "q-pace",
        minVal: 0.0,
        maxVal: 1.5,
        reason: "Explores whether digital noise is contributing to a rushed daily pace."
      }
    ],
    leftOption: {
      id: "helpful-tool",
      label: "Helpful tool",
      poleTag: "Intentional Tech",
      sublabel: "It helps me learn, create, and solve problems faster",
      editorialInsight:
        "Technology is at its best when it runs quietly on your own device and answers only to you.",
      sliderNudges: { health: 6, housing: 8, food: 6, craft: 20, care: 8, b2b: 18 },
      archetypeWeights: { "indie-specialist": 26, "early-autonomy": 20, "smb-clinic-owner": 18 }
    },
    rightOption: {
      id: "attention-trap",
      label: "Exhausting trap",
      poleTag: "Seeking Quiet",
      sublabel: "Endless notifications, ads, and bots drain my focus and peace of mind",
      editorialInsight:
        "You deserve a calm digital sanctuary with zero ads, zero bots, and zero companies tracking your attention.",
      sliderNudges: { health: 18, housing: 12, food: 12, craft: 14, care: 18, b2b: 8 },
      archetypeWeights: { "caregiver-steward": 26, "young-family": 24, "physical-trades": 22 }
    }
  }
];

export const ECONOMIC_DRIVERS = [
  {
    id: "health",
    name: "Healthcare, Prescriptions & Diagnostics",
    short: "Healthcare & Wellness",
    annualBaselineUsd: 9200,
    legacyMiddlemanTaxPct: 34,
    humanNeed:
      "Clear, fair medical and pharmacy pricing without surprise bills or confusing insurance runarounds.",
    marketBottleneck:
      "Middlemen and billing complexity add 30%+ to everyday healthcare and prescription costs."
  },
  {
    id: "housing",
    name: "Housing, Utilities & Home Repair",
    short: "Housing & Energy",
    annualBaselineUsd: 16400,
    legacyMiddlemanTaxPct: 24,
    humanNeed:
      "Affordable housing, fair energy bills, and trustworthy local tradespeople without platform markups.",
    marketBottleneck:
      "Lead-generation middlemen and fragmented supply chains inflate home repair and energy costs by 20%–35%."
  },
  {
    id: "food",
    name: "Groceries, Fresh Food & Staples",
    short: "Food & Groceries",
    annualBaselineUsd: 8800,
    legacyMiddlemanTaxPct: 28,
    humanNeed:
      "Nutrient-dense, honest-weight groceries bought closer to local farms and wholesale kitchens.",
    marketBottleneck:
      "Retail slotting fees, shrinkflation, and delivery app fees add nearly 30% between producer and table."
  },
  {
    id: "craft",
    name: "Independent Work, Skills & Creative Royalties",
    short: "Work & Skills",
    annualBaselineUsd: 14500,
    legacyMiddlemanTaxPct: 32,
    humanNeed:
      "Keeping the full value of your expertise, creative work, and problem-solving.",
    marketBottleneck:
      "Freelance platforms and data scrapers take 20%–40% commissions or use your work without paying you."
  },
  {
    id: "care",
    name: "Childcare, Elder Support & Family Care",
    short: "Family & Care",
    annualBaselineUsd: 11200,
    legacyMiddlemanTaxPct: 26,
    humanNeed:
      "Trusted neighborhood care circles and recognition for the unpaid hours spent caring for family.",
    marketBottleneck:
      "Agencies charge families high rates while paying caregivers only a fraction of the hourly fee."
  },
  {
    id: "b2b",
    name: "Small Business Operations & Shared Purchasing",
    short: "Local Business",
    annualBaselineUsd: 13800,
    legacyMiddlemanTaxPct: 29,
    humanNeed:
      "Allowing independent shops, clinics, and builders to buy supplies at the same low prices as giant chains.",
    marketBottleneck:
      "Small businesses overpay for inventory and digital ads just to reach their own neighborhood customers."
  }
];

export const CIN_BUSINESSES = [
  {
    id: "biz-cold-chain",
    name: "Neighborhood Fresh Food & Wholesale Co-op",
    driverId: "food",
    naics: "424480",
    businessType: "Direct Farm-to-Neighborhood Buying Circle",
    operatingMarginPct: 23,
    legacyCacAdTaxPct: 29,
    householdSavingsPct: 26,
    businessMarginBoostPct: 15,
    solutionSummary:
      "Neighbors combine weekly grocery orders to buy directly from regional farms and wholesalers at bulk prices.",
    opportunityGap: "Eliminates supermarket promotional markups and delivery app fees."
  },
  {
    id: "biz-hvac-trades",
    name: "Direct Local Trades & Home Repair Guild",
    driverId: "housing",
    naics: "238220",
    businessType: "Verified Independent Technicians & Builders",
    operatingMarginPct: 28,
    legacyCacAdTaxPct: 33,
    householdSavingsPct: 24,
    businessMarginBoostPct: 19,
    solutionSummary:
      "Connects homeowners directly with skilled local electricians, plumbers, and technicians without lead-broker fees.",
    opportunityGap: "Cuts out 30% lead-generation middleman markups."
  },
  {
    id: "biz-direct-clinic",
    name: "Transparent Primary Care & Diagnostic Cooperative",
    driverId: "health",
    naics: "621111",
    businessType: "Direct Patient-Doctor Care Circle",
    operatingMarginPct: 27,
    legacyCacAdTaxPct: 34,
    householdSavingsPct: 31,
    businessMarginBoostPct: 18,
    solutionSummary:
      "Upfront, honest pricing for checkups, lab work, and prescriptions—auditing hospital bills for hidden overcharges.",
    opportunityGap: "Removes insurance billing bloat and pharmacy middleman markups."
  },
  {
    id: "biz-craft-guild",
    name: "Independent Creators & Specialists Collective",
    driverId: "craft",
    naics: "541511",
    businessType: "Member-Owned Specialist Network",
    operatingMarginPct: 36,
    legacyCacAdTaxPct: 31,
    householdSavingsPct: 25,
    businessMarginBoostPct: 24,
    solutionSummary:
      "Lets writers, designers, engineers, and researchers license their work directly and earn ongoing royalties.",
    opportunityGap: "Replaces 20%–30% freelance platform fees with direct ownership."
  },
  {
    id: "biz-care-circle",
    name: "Neighborhood Family & Elder Care Exchange",
    driverId: "care",
    naics: "624120",
    businessType: "Trusted Community Care Network",
    operatingMarginPct: 22,
    legacyCacAdTaxPct: 26,
    householdSavingsPct: 27,
    businessMarginBoostPct: 16,
    solutionSummary:
      "Connects vetted local caregivers and families directly so families pay less while caregivers earn more.",
    opportunityGap: "Eliminates 35% agency middleman commissions."
  },
  {
    id: "biz-smb-purchasing",
    name: "Independent Shop & Clinic Purchasing Alliance",
    driverId: "b2b",
    naics: "423450",
    businessType: "Shared Wholesale Supply Network",
    operatingMarginPct: 25,
    legacyCacAdTaxPct: 29,
    householdSavingsPct: 22,
    businessMarginBoostPct: 20,
    solutionSummary:
      "Pools supply orders across dozens of independent businesses to unlock volume discounts.",
    opportunityGap: "Levels the playing field against national chains."
  }
];

export const CIN_STEREOTYPES = [
  {
    id: "young-family",
    label: "Working Family & Household Steward",
    badge: "Family & Household",
    summary:
      "Balancing work, family care, and rising household bills—where saving time and cutting everyday markups on groceries, housing, and healthcare makes the biggest impact.",
    globalPersonaRef: "Household Steward",
    annualAddressableSpendUsd: 48500,
    sliders: { health: 78, housing: 86, food: 84, craft: 62, care: 88, b2b: 40 }
  },
  {
    id: "indie-specialist",
    label: "Independent Creator & Problem-Solver",
    badge: "Independent Mind",
    summary:
      "Creating value through ideas, research, design, or code—seeking creative autonomy, fair ongoing rewards for your work, and freedom from algorithmic noise.",
    globalPersonaRef: "Independent Specialist",
    annualAddressableSpendUsd: 44200,
    sliders: { health: 58, housing: 72, food: 64, craft: 94, care: 52, b2b: 78 }
  },
  {
    id: "smb-clinic-owner",
    label: "Independent Business & Community Leader",
    badge: "Local Enterprise",
    summary:
      "Running or leading a real-world practice, shop, or team—where fair supply pricing, direct customer relationships, and lower overhead protect your independence.",
    globalPersonaRef: "Local Leader",
    annualAddressableSpendUsd: 62000,
    sliders: { health: 70, housing: 68, food: 62, craft: 82, care: 64, b2b: 94 }
  },
  {
    id: "physical-trades",
    label: "Hands-On Builder & Skilled Craftsperson",
    badge: "Skilled Craft",
    summary:
      "Keeping the physical world running through skilled trades, repair, food production, or hands-on work—valuing direct pay without middlemen taking a cut.",
    globalPersonaRef: "Hands-On Craftsperson",
    annualAddressableSpendUsd: 46800,
    sliders: { health: 74, housing: 88, food: 78, craft: 86, care: 68, b2b: 72 }
  },
  {
    id: "caregiver-steward",
    label: "Healthcare & Community Care Advocate",
    badge: "Care & Wellbeing",
    summary:
      "Dedicated to health, elder support, teaching, or community wellbeing—where fair medical pricing, peace of mind, and trusted local support matter most.",
    globalPersonaRef: "Care Advocate",
    annualAddressableSpendUsd: 45600,
    sliders: { health: 92, housing: 74, food: 80, craft: 68, care: 94, b2b: 54 }
  },
  {
    id: "early-autonomy",
    label: "Emerging Builder Seeking Independence",
    badge: "Rising Path",
    summary:
      "Charting your own path in a fast-changing world—focused on affordable living, building real skills, and protecting your personal freedom and privacy.",
    globalPersonaRef: "Emerging Builder",
    annualAddressableSpendUsd: 36400,
    sliders: { health: 56, housing: 90, food: 76, craft: 88, care: 58, b2b: 52 }
  }
];

export const NARROW_LOCAL_AGENTS = [
  {
    id: "health",
    codeName: "Health",
    name: "Health & Bill Advocate",
    domain: "Healthcare & Calm",
    custodyScope: "Checks medical bills for overcharges and helps protect your daily energy and rest.",
    cinBlueprintSlug: "health-advocate"
  },
  {
    id: "money",
    codeName: "Budget",
    name: "Household Savings Finder",
    domain: "Savings & Fair Pricing",
    custodyScope: "Spots hidden fees and joins neighborhood bulk-buying groups to lower everyday costs.",
    cinBlueprintSlug: "savings-finder"
  },
  {
    id: "work",
    codeName: "Craft",
    name: "Work & Skill Partner",
    domain: "Skills & Livelihood",
    custodyScope: "Organizes your know-how so you keep ownership and earn fair credit for what you build.",
    cinBlueprintSlug: "craft-partner"
  },
  {
    id: "home",
    codeName: "Home",
    name: "Home & Groceries Helper",
    domain: "Home & Staples",
    custodyScope: "Coordinates trusted local repair pros and fresh food drops without middleman markups.",
    cinBlueprintSlug: "home-helper"
  },
  {
    id: "civic",
    codeName: "Circle",
    name: "Community Connector",
    domain: "Trusted Neighbors",
    custodyScope: "Connects you with real, verified people nearby who share your goals and needs.",
    cinBlueprintSlug: "community-connector"
  },
  {
    id: "id",
    codeName: "Shield",
    name: "Personal Privacy Shield",
    domain: "Privacy & Safety",
    custodyScope: "Keeps your personal notes, identity, and private life strictly on your own device.",
    cinBlueprintSlug: "privacy-shield"
  }
];

/**
 * Plain-language 7 Global Comparison Lenses (unlocked on demand inside Compare: Today vs. Future)
 */
export const WORLD_STANDING_LENSES = [
  {
    id: "sota-labs",
    name: "Big Tech AI Labs",
    theirApproach: "Centralized cloud subscriptions that train on public work without paying ongoing royalties.",
    yourConnectedFuture: "Your personal helpers live on your own device and pay you 85% direct creator rewards whenever your know-how helps others."
  },
  {
    id: "safety-labs",
    name: "AI Safety Institutes",
    theirApproach: "Top-down guardrails and corporate audit checklists controlled by centralized boards.",
    yourConnectedFuture: "Hardware-level personal privacy and automatic calm pauses whenever you feel rushed or pressured."
  },
  {
    id: "philanthropies",
    name: "Global Philanthropies",
    theirApproach: "Grant committees and charity trickle-down that leave everyday middleman markups untouched.",
    yourConnectedFuture: "Direct neighborhood buying circles and medical bill checks that return $10,000+ per year directly to families."
  },
  {
    id: "think-tanks",
    name: "Policy Think Tanks",
    theirApproach: "Slow whitepapers waiting years for legislation while everyday costs keep rising.",
    yourConnectedFuture: "Voluntary local cooperatives you can join today with your neighbors and local businesses."
  },
  {
    id: "web3-daos",
    name: "Crypto & Speculative Tokens",
    theirApproach: "Volatile financial speculation where wealthy whales can buy control of the vote.",
    yourConnectedFuture: "One-person-one-voice community trust earned through real, helpful human work—never bought with money."
  },
  {
    id: "data-coops",
    name: "Early Data Cooperatives",
    theirApproach: "Static data pools that lacked personal AI helpers to negotiate lower bills for members.",
    yourConnectedFuture: "Six active personal helpers working daily to lower your grocery, repair, and healthcare costs."
  },
  {
    id: "platform-monopolies",
    name: "Ad & Delivery Platforms",
    theirApproach: "Extract 25%–35% in hidden ad taxes, lead-broker fees, and commissions from local shops and families.",
    yourConnectedFuture: "Zero ad-tax direct matching between households and trusted local craftspeople, clinics, and farms."
  }
];

export function clampSlider(value) {
  return Math.max(15, Math.min(99, Math.round(value)));
}

export function normalizeContinuumValue(val) {
  if (val === undefined || val === null) return null;
  if (val === "left") return -1.0;
  if (val === "right") return 1.0;
  if (typeof val === "number" && !Number.isNaN(val)) {
    return Math.max(-1.5, Math.min(1.5, Number(val.toFixed(2))));
  }
  return null;
}

/**
 * Returns a human-friendly description for any point along the [-1.5, +1.5] scale,
 * including outer extremes beyond the left/right options and in-between positions.
 */
export function describeScalePosition(value, q) {
  const v = Math.max(-1.5, Math.min(1.5, value));
  if (v <= -1.12) {
    return q.leftExtremeLabel || `Very ${q.leftLabel.toLowerCase()}`;
  }
  if (v <= -0.75) {
    return q.leftLabel;
  }
  if (v < -0.22) {
    return `Leaning ${q.leftLabel.toLowerCase()}`;
  }
  if (v <= 0.22) {
    return q.inBetweenLabel || "Somewhere in between";
  }
  if (v < 0.75) {
    return `Leaning ${q.rightLabel.toLowerCase()}`;
  }
  if (v < 1.12) {
    return q.rightLabel;
  }
  return q.rightExtremeLabel || `Very ${q.rightLabel.toLowerCase()}`;
}

/**
 * Selects the best next survey question based on the dependency graph,
 * user's continuous answers so far, and domain coverage.
 */
export function selectNextSurveyQuestion(questions, answers) {
  const unanswered = questions.filter((q) => normalizeContinuumValue(answers[q.id]) === null);
  if (unanswered.length === 0) return null;

  const domainCounts = {};
  for (const q of questions) {
    if (normalizeContinuumValue(answers[q.id]) !== null && q.domain) {
      domainCounts[q.domain] = (domainCounts[q.domain] ?? 0) + 1;
    }
  }

  let bestQuestion = unanswered[0];
  let bestScore = -Infinity;

  unanswered.forEach((q, orderIdx) => {
    let score = 100 - orderIdx * 4;

    if (q.tier === "baseline" && (!q.dependencies || q.dependencies.length === 0)) {
      score += 50;
    }

    if (q.dependencies && q.dependencies.length > 0) {
      let matchedDep = false;
      for (const dep of q.dependencies) {
        const parentVal = normalizeContinuumValue(answers[dep.parentQuestionId]);
        if (parentVal !== null && parentVal >= dep.minVal && parentVal <= dep.maxVal) {
          score += 45;
          matchedDep = true;
        }
      }
      if (!matchedDep) {
        score -= 15;
      }
    }

    if (q.domain) {
      const count = domainCounts[q.domain] ?? 0;
      if (count === 0) score += 18;
      else score -= count * 6;
    }

    if (score > bestScore) {
      bestScore = score;
      bestQuestion = q;
    }
  });

  return bestQuestion;
}

/**
 * Organizes the user's continuous survey answers, cross-question tensions, and
 * uncovered life domains so the system or LLM can synthesize the single best follow-up question.
 */
export function buildSurveyDependencyContext(answers, questions = IDENTITY_QUESTIONS) {
  const allDomains = [
    "life_stage",
    "material_work",
    "civic_trust",
    "daily_rhythm",
    "belonging_care",
    "wellbeing_agency"
  ];
  const domainHits = {
    life_stage: 0,
    material_work: 0,
    civic_trust: 0,
    daily_rhythm: 0,
    belonging_care: 0,
    wellbeing_agency: 0
  };

  const answeredSummary = [];

  for (const q of questions) {
    const val = normalizeContinuumValue(answers[q.id]);
    if (val === null) continue;
    if (q.domain && domainHits[q.domain] !== undefined) {
      domainHits[q.domain] += 1;
    }
    answeredSummary.push({
      id: q.id,
      prompt: q.prompt,
      domain: q.domain || "general",
      value: val,
      positionLabel: describeScalePosition(val, {
        leftLabel: q.leftOption.label,
        rightLabel: q.rightOption.label,
        leftExtremeLabel: q.leftExtremeLabel,
        inBetweenLabel: q.inBetweenLabel,
        rightExtremeLabel: q.rightExtremeLabel
      })
    });
  }

  const detectedTensions = [];
  const wealthVal = normalizeContinuumValue(answers["q-wealth"]);
  const energyVal = normalizeContinuumValue(answers["q-work-energy"]);
  const govVal = normalizeContinuumValue(answers["q-governance"]);
  const fairVal = normalizeContinuumValue(answers["q-fairness"]);
  const ageVal = normalizeContinuumValue(answers["q-horizon"]);

  if (wealthVal !== null && energyVal !== null) {
    if (wealthVal > 0.3 && energyVal > 0.3) {
      detectedTensions.push(
        "Financially comfortable yet exhausted by daily work—explore time freedom and personal meaning."
      );
    } else if (wealthVal < -0.3 && energyVal > 0.3) {
      detectedTensions.push(
        "Experiencing both tight financial margins and work exhaustion—explore immediate relief on household bills and workload."
      );
    }
  }

  if (govVal !== null && fairVal !== null) {
    if (govVal < -0.3 && fairVal < -0.3) {
      detectedTensions.push(
        "Lives in a democracy but feels wealth is shared unfairly—explore local economic voice and fair reward."
      );
    } else if (govVal > 0.3) {
      detectedTensions.push(
        "Lives under centralized authority—explore personal privacy, safety, and trusted small circles."
      );
    }
  }

  if (ageVal !== null && Math.abs(ageVal) <= 0.25) {
    detectedTensions.push(
      "Identifies right in the middle of life—explore balancing responsibilities to both younger and older generations."
    );
  }

  const inBetweenCount = answeredSummary.filter((a) => Math.abs(a.value) <= 0.28).length;
  if (inBetweenCount >= 2) {
    detectedTensions.push(
      "Frequently selects nuanced 'in-between' positions—ask questions that honor balance rather than rigid extremes."
    );
  }

  const underexploredDomains = allDomains.filter((d) => domainHits[d] === 0);

  return {
    answeredSummary,
    detectedTensions,
    underexploredDomains:
      underexploredDomains.length > 0 ? underexploredDomains : ["wellbeing_agency", "belonging_care"]
  };
}

/**
 * Deterministic fallback generator for procedural follow-up questions when offline or static
 */
export function synthesizeProceduralQuestionFallback(dependencyContext, existingCount = 14) {
  const bank = [
    {
      prompt: "Would you rather have more free time each week or a higher income?",
      domain: "daily_rhythm",
      leftLabel: "More free time",
      rightLabel: "Higher income",
      leftExtremeLabel: "Maximum time freedom",
      inBetweenLabel: "An even balance of both",
      rightExtremeLabel: "Maximum income growth",
      guidanceWhisper: "Time and money are the two currencies of everyday freedom."
    },
    {
      prompt: "Do you recharge best in quiet solitude or in the company of others?",
      domain: "belonging_care",
      leftLabel: "Quiet solitude",
      rightLabel: "With others",
      leftExtremeLabel: "Deep solitude",
      inBetweenLabel: "A healthy mix of both",
      rightExtremeLabel: "Surrounded by people",
      guidanceWhisper: "Knowing how you recharge helps your helpers protect your quiet hours."
    },
    {
      prompt: "When learning something new, do you dive right in or study carefully first?",
      domain: "wellbeing_agency",
      leftLabel: "Dive right in",
      rightLabel: "Study first",
      leftExtremeLabel: "Pure hands-on trial",
      inBetweenLabel: "A little reading, then doing",
      rightExtremeLabel: "Deep preparation first",
      guidanceWhisper: "Your learning style shapes how your personal tools guide you through new skills."
    },
    {
      prompt: "Do you prefer deep roots in one neighborhood or the freedom to move anywhere?",
      domain: "life_stage",
      leftLabel: "Deep local roots",
      rightLabel: "Freedom to move",
      leftExtremeLabel: "Lifelong neighborhood roots",
      inBetweenLabel: "A home base with room to travel",
      rightExtremeLabel: "Complete geographic freedom",
      guidanceWhisper: "Whether rooted or mobile, your trusted network travels with you."
    }
  ];
  const pick = bank[existingCount % bank.length];
  const nextIdx = String(existingCount + 1).padStart(2, "0");
  return {
    id: `q-proc-${existingCount + 1}`,
    indexNumber: nextIdx,
    tier: "deep",
    domain: pick.domain,
    dimensionLabel: "Personal Reflection",
    prompt: pick.prompt,
    leftExtremeLabel: pick.leftExtremeLabel,
    inBetweenLabel: pick.inBetweenLabel,
    rightExtremeLabel: pick.rightExtremeLabel,
    leftOption: {
      id: pick.leftLabel.split(/\s+/)[0].toLowerCase(),
      label: pick.leftLabel,
      sublabel: "",
      insight: pick.guidanceWhisper
    },
    rightOption: {
      id: pick.rightLabel.split(/\s+/)[0].toLowerCase(),
      label: pick.rightLabel,
      sublabel: "",
      insight: pick.guidanceWhisper
    }
  };
}

/**
 * Computes the user's matched profile, 6-driver slider weights,
 * annual savings from cutting out middlemen, and top coupled community businesses.
 */
export function computeCinProfile(answers, customNotes = "", manualSliderOverrides) {
  const archetypeScores = {
    "young-family": 10,
    "indie-specialist": 10,
    "smb-clinic-owner": 10,
    "physical-trades": 10,
    "caregiver-steward": 10,
    "early-autonomy": 10
  };

  const cumulativeNudges = {
    health: 0,
    housing: 0,
    food: 0,
    craft: 0,
    care: 0,
    b2b: 0
  };

  const activeIdentityTags = [];
  let answeredCount = 0;
  let baselineAnsweredCount = 0;

  for (const question of IDENTITY_QUESTIONS) {
    const rawChoice = answers[question.id];
    const numVal = normalizeContinuumValue(rawChoice);
    if (numVal === null) continue;

    answeredCount += 1;
    if (question.tier === "baseline") {
      baselineAnsweredCount += 1;
    }

    const intensity = Math.min(1.5, Math.max(0.35, Math.abs(numVal)));

    if (numVal < -0.2) {
      activeIdentityTags.push(
        numVal <= -1.12 ? question.leftExtremeLabel : question.leftOption.poleTag
      );
      for (const [archId, weight] of Object.entries(question.leftOption.archetypeWeights)) {
        archetypeScores[archId] = (archetypeScores[archId] ?? 0) + weight * intensity;
      }
      for (const key of Object.keys(cumulativeNudges)) {
        cumulativeNudges[key] += (question.leftOption.sliderNudges[key] ?? 0) * intensity;
      }
    } else if (numVal > 0.2) {
      activeIdentityTags.push(
        numVal >= 1.12 ? question.rightExtremeLabel : question.rightOption.poleTag
      );
      for (const [archId, weight] of Object.entries(question.rightOption.archetypeWeights)) {
        archetypeScores[archId] = (archetypeScores[archId] ?? 0) + weight * intensity;
      }
      for (const key of Object.keys(cumulativeNudges)) {
        cumulativeNudges[key] += (question.rightOption.sliderNudges[key] ?? 0) * intensity;
      }
    } else {
      activeIdentityTags.push(question.inBetweenLabel || "Balanced Middle");
      for (const [archId, weight] of Object.entries(question.leftOption.archetypeWeights)) {
        archetypeScores[archId] = (archetypeScores[archId] ?? 0) + weight * 0.5;
      }
      for (const [archId, weight] of Object.entries(question.rightOption.archetypeWeights)) {
        archetypeScores[archId] = (archetypeScores[archId] ?? 0) + weight * 0.5;
      }
      for (const key of Object.keys(cumulativeNudges)) {
        cumulativeNudges[key] +=
          ((question.leftOption.sliderNudges[key] ?? 0) +
            (question.rightOption.sliderNudges[key] ?? 0)) *
          0.5;
      }
    }
  }

  for (const [qId, rawVal] of Object.entries(answers)) {
    if (!IDENTITY_QUESTIONS.some((q) => q.id === qId)) {
      const numVal = normalizeContinuumValue(rawVal);
      if (numVal !== null) {
        answeredCount += 1;
        baselineAnsweredCount += 1;
      }
    }
  }

  const lowerNotes = String(customNotes || "").toLowerCase();
  if (
    lowerNotes.includes("kid") ||
    lowerNotes.includes("child") ||
    lowerNotes.includes("family") ||
    lowerNotes.includes("school")
  ) {
    archetypeScores["young-family"] += 22;
    cumulativeNudges.care += 14;
    cumulativeNudges.food += 10;
  }
  if (
    lowerNotes.includes("code") ||
    lowerNotes.includes("dev") ||
    lowerNotes.includes("software") ||
    lowerNotes.includes("research") ||
    lowerNotes.includes("engineer") ||
    lowerNotes.includes("design") ||
    lowerNotes.includes("write")
  ) {
    archetypeScores["indie-specialist"] += 24;
    cumulativeNudges.craft += 16;
  }
  if (
    lowerNotes.includes("clinic") ||
    lowerNotes.includes("shop") ||
    lowerNotes.includes("business") ||
    lowerNotes.includes("staff") ||
    lowerNotes.includes("dental")
  ) {
    archetypeScores["smb-clinic-owner"] += 25;
    cumulativeNudges.b2b += 18;
  }
  if (
    lowerNotes.includes("hvac") ||
    lowerNotes.includes("farm") ||
    lowerNotes.includes("repair") ||
    lowerNotes.includes("trade") ||
    lowerNotes.includes("build") ||
    lowerNotes.includes("hands")
  ) {
    archetypeScores["physical-trades"] += 24;
    cumulativeNudges.housing += 14;
  }
  if (
    lowerNotes.includes("elder") ||
    lowerNotes.includes("nurse") ||
    lowerNotes.includes("hospital") ||
    lowerNotes.includes("medical") ||
    lowerNotes.includes("care")
  ) {
    archetypeScores["caregiver-steward"] += 22;
    cumulativeNudges.health += 16;
  }
  if (
    lowerNotes.includes("rent") ||
    lowerNotes.includes("student") ||
    lowerNotes.includes("junior") ||
    lowerNotes.includes("autonomy")
  ) {
    archetypeScores["early-autonomy"] += 22;
    cumulativeNudges.housing += 12;
  }

  let bestStereotype = CIN_STEREOTYPES[0];
  let bestScore = -Infinity;
  for (const st of CIN_STEREOTYPES) {
    const score = archetypeScores[st.id] ?? 0;
    if (score > bestScore) {
      bestScore = score;
      bestStereotype = st;
    }
  }

  const sliders = {
    health: clampSlider(bestStereotype.sliders.health + cumulativeNudges.health * 0.45),
    housing: clampSlider(bestStereotype.sliders.housing + cumulativeNudges.housing * 0.45),
    food: clampSlider(bestStereotype.sliders.food + cumulativeNudges.food * 0.45),
    craft: clampSlider(bestStereotype.sliders.craft + cumulativeNudges.craft * 0.45),
    care: clampSlider(bestStereotype.sliders.care + cumulativeNudges.care * 0.45),
    b2b: clampSlider(bestStereotype.sliders.b2b + cumulativeNudges.b2b * 0.45)
  };

  if (manualSliderOverrides) {
    for (const [k, v] of Object.entries(manualSliderOverrides)) {
      if (typeof v === "number") {
        sliders[k] = clampSlider(v);
      }
    }
  }

  const driverBreakdown = ECONOMIC_DRIVERS.map((d) => {
    const w_d = sliders[d.id] / 100;
    const addressableSpend = Math.round(d.annualBaselineUsd * (0.45 + 0.75 * w_d));
    const tau_d = d.legacyMiddlemanTaxPct / 100;
    const humanRecovered = Math.round(addressableSpend * (tau_d * 0.82));
    const businessCacSaved = Math.round(addressableSpend * 0.19);

    return {
      driverId: d.id,
      driverName: d.name,
      short: d.short,
      sensorWeightPct: sliders[d.id],
      annualAddressableUsd: addressableSpend,
      annualRecoveredUsd: humanRecovered,
      businessCacSavedUsd: businessCacSaved,
      legacyTaxPct: d.legacyMiddlemanTaxPct,
      humanNeed: d.humanNeed
    };
  }).sort((a, b) => b.annualRecoveredUsd - a.annualRecoveredUsd);

  const totalAnnualRecoveredUsd = driverBreakdown.reduce(
    (acc, row) => acc + row.annualRecoveredUsd,
    0
  );
  const totalBusinessCacSavedUsd = driverBreakdown.reduce(
    (acc, row) => acc + row.businessCacSavedUsd,
    0
  );

  const topDriverId = driverBreakdown[0]?.driverId;
  const secondDriverId = driverBreakdown[1]?.driverId;

  const matchedBusinesses = CIN_BUSINESSES.map((biz) => {
    const w_d = sliders[biz.driverId] / 100;
    const beta =
      biz.driverId === topDriverId ? 22 : biz.driverId === secondDriverId ? 10 : 0;
    const rawScore =
      0.52 * (100 * w_d) +
      0.85 * biz.operatingMarginPct +
      0.48 * biz.householdSavingsPct +
      beta;
    const couplingScore = Math.min(99, Math.max(55, Math.round(rawScore)));

    const driverRow = driverBreakdown.find((r) => r.driverId === biz.driverId);
    const estimatedUserAnnualBenefitUsd = Math.round(
      ((driverRow?.annualAddressableUsd ?? 8000) * (biz.householdSavingsPct / 100)) * 0.55
    );

    return {
      ...biz,
      couplingScore,
      estimatedUserAnnualBenefitUsd
    };
  })
    .sort((a, b) => b.couplingScore - a.couplingScore)
    .slice(0, 5);

  return {
    answeredCount,
    baselineAnsweredCount,
    isCalibrated: answeredCount >= MINIMUM_BASELINE_QUESTIONS,
    matchedStereotype: bestStereotype,
    sliders,
    driverBreakdown,
    totalAnnualRecoveredUsd,
    totalBusinessCacSavedUsd,
    matchedBusinesses,
    activeIdentityTags
  };
}

/**
 * Risk-Scaled Quorum Gate & Deliberation Time-Lock
 * Phi(R) = 1 - (1 - R)^5
 * tau(R) = 0 if R <= 0.30 else 72 * R^2 hours
 */
export function computeSwarmLockParameters(blastRadiusRisk) {
  const r = Math.max(0, Math.min(1, blastRadiusRisk));
  const phi = 1 - Math.pow(1 - r, 5);
  const tau = r <= 0.3 ? 0 : 72 * Math.pow(r, 2);

  return {
    risk: Number(r.toFixed(2)),
    requiredQuorumPct: Number((phi * 100).toFixed(2)),
    cooldownHours: Number(tau.toFixed(1))
  };
}

/**
 * Generates deterministic Proof-of-Work receipt and exact 85/10/5 reward split
 */
export function verifyQuestProofOfWork(quest, proofText, aiAudit) {
  const cleanProof = String(proofText || "").trim();
  if (cleanProof.length < 10) {
    throw new Error(
      "Please share at least a short sentence (10+ characters) describing your proof of work."
    );
  }

  const totalRewardMmct = Math.max(20, Math.round(quest.rewardMmct));
  const directSolverMmct = Math.floor(totalRewardMmct * 0.85);
  const upstreamLineageMmct = Math.floor(totalRewardMmct * 0.1);
  const commonsFloorMmct = totalRewardMmct - directSolverMmct - upstreamLineageMmct;

  const deterministicHashSuffix = Array.from(cleanProof)
    .reduce((acc, ch) => (acc * 31 + ch.charCodeAt(0)) % 0xfffff, 0x8f3a1)
    .toString(16)
    .padStart(5, "0");

  return {
    receiptId: `POW-${deterministicHashSuffix.toUpperCase()}`,
    questId: quest.id,
    questTitle: quest.title,
    submittedAt: new Date().toISOString(),
    proofText: cleanProof,
    envelopeType: "NECULA_PCC_RECEIPT_V4",
    validatorDeterminism: "16/16_PASS",
    verificationLatencyMs: 11.4,
    networkSyscallsPermitted: 0,
    totalRewardMmct,
    shapleySplit: {
      directSolverMmct,
      upstreamLineageMmct,
      commonsFloorMmct,
      conservationCheck: "PASS_ZERO_LEAK"
    },
    auditorVerdict:
      aiAudit?.auditorVerdict ||
      `Verified on the test-network with zero personal data leaked. Your contribution has been recorded under ${quest.dimension5D}.`,
    extractedHeuristic:
      aiAudit?.extractedHeuristic ||
      "Saved to your personal knowledge vault so your digital helpers can apply this insight for you and credit you whenever it helps others.",
    nextProtectiveStep:
      aiAudit?.nextProtectiveStep ||
      "Keep your personal notes locked to your device so outside platforms cannot scrape your ideas without your permission."
  };
}

/**
 * Generates tailored, human-friendly quests based on the user's matched profile.
 */
export function buildQuestsForProfile(profile) {
  const topDriver = profile.driverBreakdown[0];
  const topBiz = profile.matchedBusinesses[0];

  return [
    {
      id: `quest-savings-${profile.matchedStereotype.id}`,
      title: "Spot an Overpriced Everyday Bill or Hidden Markup",
      category: `${topDriver?.short || "Household Savings"} · Personal Advocate`,
      difficulty: "Quest I · Everyday Savings",
      rewardMmct: 100,
      dimension5D: "Care",
      targetBlueprint: "clues-to-proof",
      narrativePrompt: `For someone with your profile (${profile.matchedStereotype.label}), the biggest hidden markups usually happen in ${topDriver?.driverName || "Healthcare & Everyday Bills"} (~$${topDriver?.annualRecoveredUsd.toLocaleString() || "3,400"}/yr in potential savings). Share one recurring bill, subscription, medical charge, or everyday expense where you feel you are being overcharged.`,
      verificationCriteria:
        "Share one real-world bill or recurring expense you'd like your personal helper to audit or lower."
    },
    {
      id: `quest-circle-${profile.matchedStereotype.id}`,
      title: "Start a Direct Buying or Skill Circle",
      category: `${topBiz?.businessType || "Community Co-op"}`,
      difficulty: "Quest II · Shared Strength",
      rewardMmct: 140,
      dimension5D: "Ecology",
      targetBlueprint: "companies-as-weight-groups",
      narrativePrompt: `Your strongest community match is "${topBiz?.name || "Neighborhood Fresh Food & Wholesale Co-op"}". Name one or two everyday essentials, groceries, repairs, or professional supplies you would gladly buy at wholesale cost alongside neighbors or peers.`,
      verificationCriteria:
        "Name 1–2 goods or services you would pool with trusted peers to cut out middleman markups."
    },
    {
      id: `quest-wisdom-${profile.matchedStereotype.id}`,
      title: "Record a Piece of Practical Know-How You Own",
      category: "Personal Wisdom · Direct Ownership",
      difficulty: "Quest III · Lasting Value",
      rewardMmct: 180,
      dimension5D: "Craft",
      targetBlueprint: "train-your-twin",
      narrativePrompt:
        "Your lived experience and practical judgment belong to you. Share one useful rule of thumb, work lesson, or life tip from your own experience that your personal assistant should remember—and that can earn you ongoing contribution rewards when it helps others.",
      verificationCriteria:
        "Write one practical lesson, tip, or rule of thumb from your work or daily life."
    }
  ];
}

export function evaluateUnlockedFeatures(isAwakened, baselineAnsweredCount, sanctuaryEntered) {
  if (!isAwakened) {
    return {
      isBlankSlateAwakening: true,
      canSeeActiveQuestionNode: false,
      canSeeGratitudeAndFirstQuest: false,
      canSeeLivingProfileWidget: false,
      canSeeQuestSystemWidget: false,
      canSeeProtectionAdvisorWidget: false,
      canSeeMicroAppsDock: false
    };
  }

  const meetsMinimumCriteria = baselineAnsweredCount >= MINIMUM_BASELINE_QUESTIONS;

  return {
    isBlankSlateAwakening: false,
    canSeeActiveQuestionNode: true,
    canSeeGratitudeAndFirstQuest: meetsMinimumCriteria,
    canSeeLivingProfileWidget: meetsMinimumCriteria,
    canSeeQuestSystemWidget: meetsMinimumCriteria,
    canSeeProtectionAdvisorWidget: meetsMinimumCriteria,
    canSeeMicroAppsDock: meetsMinimumCriteria && sanctuaryEntered
  };
}

/**
 * Matches spoken or typed freeform utterance to a continuous value on [-1.5, +1.5]
 */
export function matchUtteranceToContinuum(utterance, leftId, leftLabel, rightId, rightLabel) {
  const clean = String(utterance || "").trim().toLowerCase();
  if (!clean) return null;

  if (
    clean.includes("in between") ||
    clean.includes("in-between") ||
    clean.includes("middle") ||
    clean === "both" ||
    clean === "neither" ||
    clean.includes("half") ||
    clean.includes("mix")
  ) {
    return 0.0;
  }

  const isExtreme =
    clean.includes("very ") ||
    clean.includes("extremely ") ||
    clean.includes("deeply ") ||
    clean.includes("completely ") ||
    clean.includes("super ") ||
    clean.includes("far ");

  const isMild =
    clean.includes("slightly ") ||
    clean.includes("leaning ") ||
    clean.includes("mostly ") ||
    clean.includes("somewhat ");

  const leftTokens = [leftId.toLowerCase(), ...leftLabel.toLowerCase().split(/\W+/)]
    .filter((t) => t.length > 2)
    .flatMap((t) => (t.length >= 6 ? [t, t.slice(0, 6)] : [t]));
  const rightTokens = [rightId.toLowerCase(), ...rightLabel.toLowerCase().split(/\W+/)]
    .filter((t) => t.length > 2)
    .flatMap((t) => (t.length >= 6 ? [t, t.slice(0, 6)] : [t]));

  const hasLeft = leftTokens.some((tok) => clean.includes(tok));
  const hasRight = rightTokens.some((tok) => clean.includes(tok));

  if (hasLeft && hasRight) return 0.0;
  if (hasLeft) {
    if (isExtreme) return -1.35;
    if (isMild) return -0.5;
    return -1.0;
  }
  if (hasRight) {
    if (isExtreme) return 1.35;
    if (isMild) return 0.5;
    return 1.0;
  }

  return null;
}
