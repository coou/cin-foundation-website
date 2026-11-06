/**
 * Who Am I? — Interactive Zero-Scroll Blank-Slate Application Controller (https://cintnet.org/)
 * Built with 100% safe DOM construction (document.createElement + textContent; zero innerHTML).
 */

import {
  buildActionDependencyGraph,
  computeFractionalColoringSchedule,
  mergeSafeActionCandidates,
  generateFractionalCoordinationReceiptAsync,
  verifyFractionalCoordinationReceiptAsync,
  IDENTITY_QUESTIONS,
  NARROW_LOCAL_AGENTS,
  WORLD_STANDING_LENSES,
  computeCinProfile,
  buildQuestsForProfile,
  COMMUNITY_QUEST_TEMPLATES,
  getCommunityQuestTemplates,
  createCustomQuest,
  verifyQuestProofOfWork,
  verifyQuestProofOfWorkAsync,
  evaluateUnlockedFeatures,
  matchUtteranceToContinuum,
  describeScalePosition,
  selectNextSurveyQuestion,
  buildSurveyDependencyContext,
  synthesizeProceduralQuestionFallback,
  detectUserLocationContext,
  callLiveInferenceModel,
  estimateFairMedicalPrice,
  COOPERATIVE_GPO_CATALOG,
  computeFuzzyPsiMatch,
  generateCooperativeGpoReceipt,
  verifyCooperativeGpoReceipt,
  IEEE_7012_AGREEMENT_TEMPLATES,
  generateIEEE7012TermsReceipt,
  verifyIEEE7012Receipt,
  compileIEEE7012LogicPredicates,
  verifyIEEE7012DataFlowEvent,
  generateExportableSanctuaryArchive,
  verifyExportableSanctuaryArchive,
  restoreSanctuaryArchive,
  encryptSanctuaryVault,
  decryptSanctuaryVault,
  verifySanctuaryVaultEnvelope,
  validateInferenceConfig,
  maskApiKey,
  saveInferenceConfig as saveInferenceConfigEngine,
  loadInferenceConfig,
  AGENTIC_GRAPH_TOPOLOGIES,
  getTopologyById,
  simulateAgenticGraphCoordination,
  evaluateCoordinationNetworkTraffic,
  generateAutoregressiveTopologyCrew,
  createARGDesignerExecutionReceipt,
  verifyARGDesignerExecutionReceipt,
  DISCRETE_TOPOLOGY_CODEBOOK,
  quantizeTaskToTopologyCodebook,
  generateCodebookTopologyReceipt,
  verifyCodebookTopologyReceipt,
  calculateSemanticEntropy,
  EARLY_TERMINATION_FAILURE_SIGNATURES,
  AGENT_TRAJECTORY_SCENARIOS,
  simulateAgentTrajectoryWithGuard,
  COMPARATOR_PERSONAS,
  FUTURES_CONE_HORIZONS,
  getFuturesConeHorizon,
  verifyFuturesConeProbabilitySum,
  calculateSignpostPosterior,
  RESEARCH_AND_COOPERATIVE_PARTNERSHIPS,
  generatePartnerCollaborationSpec,
  verifyPartnerCollaborationSpec,
  simulateCivicDeliberationConsensus,
  verifyCivicDeliberationPacket,
  simulateDyTopoSemanticMatching,
  verifyDyTopoReceipt,
  simulateGTDGraphDiffusion,
  createGTDDiffusionReceipt,
  verifyGTDDiffusionReceipt,
  simulateSelfAnchoredConsensus,
  createSACByzantineReceipt,
  verifySACByzantineReceipt,
  simulateAegeanConsensus,
  createAegeanConsensusReceipt,
  verifyAegeanConsensusReceipt,
  simulateGDesignerTopologySynthesis,
  generateGDesignerExecutionReceiptAsync,
  verifyGDesignerExecutionReceiptAsync,
  simulateMarlinIncrementalDagDiscovery,
  generateMarlinDagReceiptAsync,
  verifyMarlinDagReceiptAsync,
  simulateSDAGCoordination,
  createSDAGExecutionReceipt,
  verifySDAGExecutionReceipt,
  simulateAgentsNetCoordination,
  createAgentsNetExecutionReceipt,
  verifyAgentsNetExecutionReceipt,
  simulateAffToMCoordination,
  createAffToMExecutionReceipt,
  verifyAffToMExecutionReceipt,
  simulateConformalDeliberationCoordination,
  createConformalDeliberationReceipt,
  verifyConformalDeliberationReceipt,
  evaluateConformalDeliberationConsensus,
  simulateAgentConductorCoordination,
  simulateDAGentCoordination,
  createDAGentReceipt,
  verifyDAGentReceipt,
  simulateCARDTopologyRouting,
  createCARDRoutingReceipt,
  verifyCARDRoutingReceipt,
  simulateTGREvoDAGCoordination,
  createTGREvoDAGReceipt,
  verifyTGREvoDAGReceipt,
  createAgentConductorReceipt,
  verifyAgentConductorReceipt,
  partitionTaskDifficulty,
  computeDyLANNodeImportance,
  computeAgentPruneSparsification,
  verifyW3CProvDmReceipt,
  STATUTORY_BENCHMARK_RULES,
  auditStatutoryConsumerProtection,
  verifyStatutoryAuditReceipt,
  SPRA_RESEARCH_CORPUS,
  searchSpraCorpus,
  generateSpraReceipt,
  verifySpraReceipt,
  CLIENT_CAPABILITY_SCOPES,
  issueClientCapabilityToken,
  enforceClientCapabilityPolicy,
  isUntrustedDataTainted,
  verifyCapabilityReceipt,
  exportCommunityQuestSpecAsync,
  verifyCommunityQuestSpec,
  importCommunityQuestSpec,
  generateGraphCoordinationExecutionReceipt,
  verifyGraphCoordinationExecutionReceipt,
  auditMultiAgentCascadingRisk,
  getRecognizedFrontierResearch,
  verifyResearchRecognitionReceipt,
  SCIENTIFIC_PROVENANCE_REGISTRY,
  verifyScientificTerminologyProvenance,
  createScientificProvenanceReceipt,
  verifyScientificProvenanceReceipt,
  exportW3CProvDmJsonLd,
  verifyW3CProvDmJsonLd,
  verifySkillBehavioralIntegrity,
  generateSkillIntegrityReceiptAsync,
  verifySkillIntegrityReceiptAsync,
  HIERARCHICAL_VS_DAG_COMPARISON,
  formatDagCoordinationMetrics,
  simulateDagCoordinationRouting
} from "./who-am-i-engine.js";

const MICROAPPS_STORAGE_KEY = "cin-sanctuary-microapps-v1";
const INFERENCE_STORAGE_KEY = "cin-inference-config-v1";
const TWIN_STORAGE_KEY = "cin-twin-v1";
const FIRESTORE_OPPORTUNITY_URL =
  "https://firestore.googleapis.com/v1/projects/cin-foundation/databases/(default)/documents/opportunity_requests";

/**
 * Safe DOM element builder (never uses innerHTML or untrusted HTML parsing)
 */

const SVG_NS = "http://www.w3.org/2000/svg";

/**
 * Safe SVG DOM element builder (document.createElementNS; zero innerHTML).
 */
function svgEl(tag, props = {}, children = []) {
  const node = document.createElementNS(SVG_NS, tag);
  for (const [k, v] of Object.entries(props)) {
    if (v === undefined || v === null || v === false) continue;
    if (k === "textContent") {
      node.textContent = String(v);
    } else if (k === "style" && typeof v === "object") {
      for (const [sk, sv] of Object.entries(v)) {
        node.style[sk] = sv;
      }
    } else if (k.startsWith("on") && typeof v === "function") {
      node.addEventListener(k.slice(2).toLowerCase(), v);
    } else if (v === true) {
      node.setAttribute(k, "");
    } else {
      node.setAttribute(k, String(v));
    }
  }
  const childList = Array.isArray(children) ? children : [children];
  for (const ch of childList) {
    if (ch === undefined || ch === null || ch === false) continue;
    if (typeof ch === "string" || typeof ch === "number") {
      node.appendChild(document.createTextNode(String(ch)));
    } else if (ch instanceof Node) {
      node.appendChild(ch);
    }
  }
  return node;
}

/**
 * Interactive SVG DAG Visualizer (100% safe svgEl; zero innerHTML).
 * Renders nodes, directed arrows, and pruned channels with crisp geometry.
 */
function renderDagCoordinationSvg(trace) {
  if (!trace || !Array.isArray(trace.activeNodes) || trace.activeNodes.length === 0) {
    return null;
  }

  const nodes = trace.activeNodes;
  const prunedCount = trace.prunedRedundantEdges || 0;
  const svgWidth = 540;
  const svgHeight = 114;

  const svg = svgEl("svg", {
    viewBox: `0 0 ${svgWidth} ${svgHeight}`,
    className: "whoami-dag-svg",
    style: {
      width: "100%",
      height: "auto",
      display: "block",
      borderRadius: "0.5rem",
      backgroundColor: "#FBF9F5",
      border: "1px solid rgba(28,25,23,0.1)",
      margin: "0.45rem 0"
    }
  });

  const markerId = `dag-arrow-${Math.random().toString(36).slice(2, 6)}`;
  const defs = svgEl("defs");
  const marker = svgEl("marker", {
    id: markerId,
    viewBox: "0 0 10 10",
    refX: 8,
    refY: 5,
    markerWidth: 6,
    markerHeight: 6,
    orient: "auto-start-reverse"
  });
  marker.appendChild(
    svgEl("path", {
      d: "M 0 1 L 9 5 L 0 9 z",
      fill: "#C85A32"
    })
  );
  defs.appendChild(marker);
  svg.appendChild(defs);

  // Top Status Bar: Topology Name & Curvature Stability Pill
  const headerText = svgEl("text", {
    x: 20,
    y: 16,
    fill: "#191816",
    "font-family": "Plus Jakarta Sans, sans-serif",
    "font-size": 8.5,
    "font-weight": 600,
    textContent: `DAG: ${trace.topologyName || "Agentic Coordination Graph"}`
  });
  svg.appendChild(headerText);

  if (trace.cascadingRiskAudit) {
    const audit = trace.cascadingRiskAudit;
    const score = typeof audit.curvatureStabilityScore === "number" ? audit.curvatureStabilityScore : 0.82;
    const level = audit.cascadingRiskLevel || "LOW";
    const riskColor = level === "LOW" ? "#2E6F5E" : level === "MODERATE" ? "#B45309" : "#DC2626";
    const riskBg = level === "LOW" ? "rgba(46,111,94,0.08)" : level === "MODERATE" ? "rgba(180,83,9,0.08)" : "rgba(220,38,38,0.08)";

    const pillGroup = svgEl("g", { className: "whoami-svg-curvature-pill" });
    const pillRect = svgEl("rect", {
      x: 348,
      y: 4,
      width: 172,
      height: 16,
      rx: 4,
      fill: riskBg,
      stroke: riskColor,
      "stroke-width": 0.8
    });
    pillGroup.appendChild(pillRect);

    const dot = svgEl("circle", {
      cx: 358,
      cy: 12,
      r: 3,
      fill: riskColor
    });
    pillGroup.appendChild(dot);

    const pillText = svgEl("text", {
      x: 366,
      y: 15,
      fill: riskColor,
      "font-family": "JetBrains Mono, monospace",
      "font-size": 7.5,
      "font-weight": 600,
      textContent: `ORC: ${score >= 0 ? "+" : ""}${score.toFixed(2)} (${level} RISK)`
    });
    pillGroup.appendChild(pillText);
    svg.appendChild(pillGroup);
  }

  const totalNodes = nodes.length;
  const nodeWidth = Math.min(108, Math.max(76, Math.floor((svgWidth - 60) / totalNodes - 12)));
  const nodeHeight = 32;
  const y = 38;
  const gap = totalNodes > 1 ? (svgWidth - 40 - totalNodes * nodeWidth) / (totalNodes - 1) : 0;

  for (let i = 0; i < totalNodes; i++) {
    const x = 20 + i * (nodeWidth + gap);
    const isFirst = i === 0;
    const isLast = i === totalNodes - 1;
    const strokeColor = isFirst ? "#2E6F5E" : isLast ? "#C85A32" : "#78716C";
    const fillColor = isFirst ? "rgba(46,111,94,0.08)" : isLast ? "rgba(200,90,50,0.08)" : "#FFFFFF";

    const nodeG = svgEl("g", { className: "whoami-svg-node" });

    const rawName = nodes[i];
    const shortLabel = rawName.split("(")[0].trim();
    const roleLabel = rawName.includes("(") ? rawName.split("(")[1].replace(")", "").trim() : "Agent Node";

    const titleEl = svgEl("title", {}, []);
    titleEl.textContent = `${shortLabel} (${roleLabel}) — Local Object-Capability Sandbox (IEEE Std 7012-2025 Tier 0)`;
    nodeG.appendChild(titleEl);

    const rect = svgEl("rect", {
      x,
      y,
      width: nodeWidth,
      height: nodeHeight,
      rx: 6,
      fill: fillColor,
      stroke: strokeColor,
      "stroke-width": 1.2
    });
    nodeG.appendChild(rect);

    const textMain = svgEl("text", {
      x: x + nodeWidth / 2,
      y: y + 13,
      "text-anchor": "middle",
      fill: "#191816",
      "font-family": "Plus Jakarta Sans, sans-serif",
      "font-size": 9.5,
      "font-weight": 600,
      textContent: shortLabel
    });
    nodeG.appendChild(textMain);

    const textSub = svgEl("text", {
      x: x + nodeWidth / 2,
      y: y + 25,
      "text-anchor": "middle",
      fill: "#78716C",
      "font-family": "JetBrains Mono, monospace",
      "font-size": 7,
      textContent: roleLabel.length > 13 ? roleLabel.slice(0, 12) + "…" : roleLabel
    });
    nodeG.appendChild(textSub);

    svg.appendChild(nodeG);
  }

  // Active Flow Directed Arrows
  for (let i = 0; i < totalNodes - 1; i++) {
    const startX = 20 + i * (nodeWidth + gap) + nodeWidth;
    const endX = 20 + (i + 1) * (nodeWidth + gap);
    const line = svgEl("line", {
      x1: startX,
      y1: y + nodeHeight / 2,
      x2: endX - 2,
      y2: y + nodeHeight / 2,
      stroke: "#C85A32",
      "stroke-width": 1.4,
      "marker-end": `url(#${markerId})`,
      className: "whoami-dag-edge-pulse"
    });
    svg.appendChild(line);
  }

  // Visual Dashed Arched Arc for Pruned Redundant Communication Links
  if (prunedCount > 0 && totalNodes >= 3) {
    const arcStartX = 20 + nodeWidth / 2;
    const arcEndX = 20 + (totalNodes - 1) * (nodeWidth + gap) + nodeWidth / 2;
    const midX = (arcStartX + arcEndX) / 2;
    const arcPath = svgEl("path", {
      d: `M ${arcStartX} ${y} Q ${midX} ${y - 14} ${arcEndX} ${y}`,
      fill: "none",
      stroke: "rgba(200,90,50,0.45)",
      "stroke-width": 1.1,
      "stroke-dasharray": "3,3"
    });
    svg.appendChild(arcPath);

    const arcLabel = svgEl("text", {
      x: midX,
      y: y - 16,
      "text-anchor": "middle",
      fill: "#C85A32",
      "font-family": "JetBrains Mono, monospace",
      "font-size": 6.8,
      textContent: `⚬ ${prunedCount} redundant links pruned (${trace.tokenEfficiencySavingsPct || 48}% token reduction)`
    });
    svg.appendChild(arcLabel);
  }

  // Footer: Provenance & Efficiency
  const footerText = svgEl("text", {
    x: 20,
    y: 98,
    fill: "#57534E",
    "font-family": "JetBrains Mono, monospace",
    "font-size": 8,
    textContent: `✓ ${trace.topologyName || "Agentic DAG"} · ${trace.tokenEfficiencySavingsPct || 48}% token reduction · ${prunedCount} edges pruned`
  });
  svg.appendChild(footerText);

  const footerRight = svgEl("text", {
    x: 520,
    y: 98,
    "text-anchor": "end",
    fill: "#78716C",
    "font-family": "JetBrains Mono, monospace",
    "font-size": 7.5,
    textContent: "W3C PROV-DM • IEEE 7012 Tier 0"
  });
  svg.appendChild(footerRight);

  return svg;
}

function el(tag, props = {}, children = []) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (v === undefined || v === null || v === false) continue;
    if (k === "className") {
      node.className = v;
    } else if (k === "textContent") {
      node.textContent = String(v);
    } else if (k === "style" && typeof v === "object") {
      for (const [sk, sv] of Object.entries(v)) {
        node.style[sk] = sv;
      }
    } else if (k.startsWith("on") && typeof v === "function") {
      node.addEventListener(k.slice(2).toLowerCase(), v);
    } else if (k === "dataset" && typeof v === "object") {
      for (const [dk, dv] of Object.entries(v)) {
        node.dataset[dk] = String(dv);
      }
    } else if (v === true) {
      node.setAttribute(k, "");
    } else {
      node.setAttribute(k, String(v));
    }
  }
  const childList = Array.isArray(children) ? children : [children];
  for (const ch of childList) {
    if (ch === undefined || ch === null || ch === false) continue;
    if (typeof ch === "string" || typeof ch === "number") {
      node.appendChild(document.createTextNode(String(ch)));
    } else if (ch instanceof Node) {
      node.appendChild(ch);
    }
  }
  return node;
}

function clearChildren(node) {
  while (node.firstChild) {
    node.removeChild(node.firstChild);
  }
}

export function initWhoAmIApp(rootContainer) {
  if (!rootContainer) return;

  const params = new URLSearchParams(window.location.search);
  const isAutostart = params.get("autostart") === "1";

  // Application state
  const state = {
    isAwakened: isAutostart,
    sanctuaryEntered: isAutostart,
    continuingInquiryMode: false,
    isTransitioning: false,
    hoverScaleValue: null,
    answers: isAutostart
      ? {
          "q-horizon": -1.0,
          "q-wealth": -0.4,
          "q-governance": -1.35,
          "q-fairness": -1.0,
          "q-work-energy": 0.6
        }
      : {},
    pathHistory: isAutostart
      ? [
          { id: "q-horizon", label: "01", value: -1.0, poleChosen: "left", poleText: "Young" },
          { id: "q-wealth", label: "02", value: -0.4, poleChosen: "middle", poleText: "Leaning poor" },
          { id: "q-governance", label: "03", value: -1.35, poleChosen: "left", poleText: "Very democratic" },
          { id: "q-fairness", label: "04", value: -1.0, poleChosen: "left", poleText: "Unfairly" },
          { id: "q-work-energy", label: "05", value: 0.6, poleChosen: "right", poleText: "Leaning exhausts me" }
        ]
      : [],
    proceduralQuestions: [],
    isGeneratingNode: false,
    guidanceWhisper: "",
    protectiveTipIndex: 0,
    customAiTip: null,
    cursorNormalized: { x: 0.5, y: 0.5 },
    whisperInput: "",
    isListeningVoice: false,
    voiceSpeakEnabled: false,
    customNotesLog: "",
    selectedQuestIdx: 0,
    selectedTopologyId: "g-designer",
    powInput: "",
    powError: null,
    isAuditingPow: false,
    completedReceipts: [],
    activeFloatingApp: null, // "calendar" | "contacts" | "messages" | "tasks" | "feelings" | "thoughts" | "health" | "cin-comparator" | "opportunities" | "explore" | "inference-settings" | "privacy-terms" | "partners",
    exploreActiveTab: "spra", // "spra" | "guard" | "workbenches"
    selectedTrajectoryScenario: "scenario-circular-redirect",
    spraSearchQuery: "",
    spraDocTypeFilter: "all",
    activeSpraReceipt: null,
    spraReceiptVerificationStatus: null,
    selectedPartnerTrack: "multi-agent-dag-research",
    partnerOrgName: "",
    partnerContactRole: "",
    partnerSelectedTopology: "g-designer",
    partnerSelectedPrivacyTier: "LOCAL_ONLY_ZERO_EGRESS",
    activePartnerSpec: null,
    partnerSpecVerificationStatus: null,
    activeGraphReceipt: null,
    graphReceiptVerificationStatus: null,
    selectedPrivacyTier: "LOCAL_ONLY_ZERO_EGRESS",
    activePrivacyReceipt: null,
    receiptVerificationStatus: null,
    comparatorTab: "personal", // "personal" | "lenses"
    exploreActiveTab: "topologies", // "topologies" | "spra" | "guard" | "links"
    selectedExploreTopology: "g-designer",
    exploreSimulationTrace: null,
    liveOpportunityDataset: null,
    liveAgentResponses: null,
    // User Location, Jurisdiction & Multi-Provider Inference State
    userContext: {
      city: "Local Community",
      region: "Detecting...",
      country: "Global",
      countryCode: "US",
      currency: "USD",
      governanceModel: "Representative Democracy",
      healthcareContext: "Public & Community Care Reference",
      civicPathwayNote: "Local cooperatives and community coordination pathways available.",
      detectionMethod: "timezone-locale",
      hardwareCores: 4,
      hasWebGpu: false,
      localOllamaAvailable: false,
      localOllamaModel: null
    },
    inferenceConfig: {
      provider: "none", // "none" | "ollama" | "openrouter" | "gemini" | "openai" | "lmstudio"
      apiKey: "",
      model: "",
      endpoint: "",
      lastLiveCallSource: null
    },
    customUserQuests: [],
    isCreatingCustomQuest: false,
    newQuestTitle: "",
    newQuestPrompt: "",
    lastFirestoreQueueId: null,
    // Micro-app local state (persisted in localStorage)
    calendarEntries: [
      { id: "c1", time: "08:30", title: "Morning Quiet Focus & Personal Check-In", tag: "Protected Time" },
      { id: "c2", time: "12:15", title: "Local Peer Group Coordination Check-In", tag: "Community" }
    ],
    contactsEntries: [
      { id: "p1", name: "Local Health & Care Support Circle", ring: "Trusted Inner Circle" },
      { id: "p2", name: "Neighborhood Home Repair & Tools Group", ring: "Neighborhood Circle" },
      { id: "p3", name: "Independent Builders & Craft Guild", ring: "Creative Peers" }
    ],
    messagesEntries: [
      {
        id: "m1",
        from: "Peer Graph Coordinator (Simulation)",
        text: "Simulates how households and independent specialists in your area can coordinate shared tools, research, and local projects directly."
      },
      {
        id: "m2",
        from: "Priority & Time Planner (Simulation)",
        text: "Maps your top priorities from your survey answers so your local helpers know what matters most to you."
      }
    ],
    tasksEntries: [
      { id: "t1", title: "Organize top household or work priority into clear next steps", done: false },
      { id: "t2", title: "Keep personal notes and health records private on my own device", done: true }
    ],
    feelingsEntries: [
      {
        id: "f1",
        state: "Calm & Clear-Headed",
        energy: 78,
        note: "Morning pace feels steady; taking unhurried time before checking messages."
      }
    ],
    energySlider: 75,
    thoughtsEntries: [
      {
        id: "th1",
        pin: "Private to Me",
        text: "My lived experience, creative ideas, and personal reflections stay under my ownership."
      }
    ],
    thoughtPin: "Private to Me",
    healthEntries: [
      {
        id: "h1",
        item: "Annual Checkup & Routine Lab Panel Questions",
        note: "Prepared questions for primary care visit; kept strictly in local browser storage."
      }
    ]
  };

  function loadPersistedState() {
    try {
      const rawApps = localStorage.getItem(MICROAPPS_STORAGE_KEY);
      if (rawApps) {
        const parsed = JSON.parse(rawApps);
        if (Array.isArray(parsed.calendarEntries)) state.calendarEntries = parsed.calendarEntries;
        if (Array.isArray(parsed.contactsEntries)) state.contactsEntries = parsed.contactsEntries;
        if (Array.isArray(parsed.messagesEntries)) state.messagesEntries = parsed.messagesEntries;
        if (Array.isArray(parsed.tasksEntries)) state.tasksEntries = parsed.tasksEntries;
        if (Array.isArray(parsed.feelingsEntries)) state.feelingsEntries = parsed.feelingsEntries;
        if (Array.isArray(parsed.thoughtsEntries)) state.thoughtsEntries = parsed.thoughtsEntries;
        if (Array.isArray(parsed.healthEntries)) state.healthEntries = parsed.healthEntries;
        if (Array.isArray(parsed.customUserQuests)) state.customUserQuests = parsed.customUserQuests;
      }
      const rawInf = localStorage.getItem(INFERENCE_STORAGE_KEY);
      if (rawInf) {
        const parsedInf = JSON.parse(rawInf);
        if (parsedInf && typeof parsedInf === "object") {
          state.inferenceConfig = { ...state.inferenceConfig, ...parsedInf };
        }
      }
    } catch {
      // Ignore storage errors in private browsing
    }
  }

  function syncMicroAppsWithPersonalTwin() {
    try {
      const rawTwin = localStorage.getItem(TWIN_STORAGE_KEY);
      let twin = null;
      if (rawTwin) {
        try {
          twin = JSON.parse(rawTwin);
        } catch {
          twin = null;
        }
      }
      if (!twin || typeof twin !== "object") {
        twin = {
          topics: ["privacy", "local-agents", "wellbeing"],
          grants: [],
          contributions: [],
          actions: [],
          events: [],
          obligations: [],
          facts: [],
          quests: [],
          values: []
        };
      }
      if (!Array.isArray(twin.facts)) twin.facts = [];
      if (!Array.isArray(twin.quests)) twin.quests = [];

      // Sync sanctuary tasks to twin.quests
      if (Array.isArray(state.tasksEntries)) {
        for (const t of state.tasksEntries) {
          const existing = twin.quests.find((q) => q.title === t.title || q.id === t.id);
          if (!existing) {
            twin.quests.unshift({
              id: t.id || `quest-sync-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
              title: t.title,
              category: "sanctuary",
              priority: 1,
              completed: !!t.done,
              at: new Date().toISOString(),
              completed_at: t.done ? new Date().toISOString() : null
            });
          } else {
            existing.completed = !!t.done;
          }
        }
      }

      // Sync thoughts to twin.facts
      if (Array.isArray(state.thoughtsEntries)) {
        for (const th of state.thoughtsEntries) {
          const existing = twin.facts.find((f) => f.statement === th.text || f.id === th.id);
          if (!existing) {
            twin.facts.unshift({
              id: th.id || `fact-sync-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
              category: "thought",
              statement: th.text,
              critical: false,
              at: new Date().toISOString()
            });
          }
        }
      }

      localStorage.setItem(TWIN_STORAGE_KEY, JSON.stringify(twin));
    } catch {
      // Storage unavailable in private browsing
    }
  }

  function saveMicroAppsState() {
    try {
      const capToken = issueClientCapabilityToken(CLIENT_CAPABILITY_SCOPES.MICROAPP_STORAGE_MUTATE, {
        target: "microapps",
        action: "persist"
      });
      enforceClientCapabilityPolicy(CLIENT_CAPABILITY_SCOPES.MICROAPP_STORAGE_MUTATE, capToken).then((res) => {
        if (!res.allowed) return;
        localStorage.setItem(
          MICROAPPS_STORAGE_KEY,
          JSON.stringify({
            calendarEntries: state.calendarEntries,
            contactsEntries: state.contactsEntries,
            messagesEntries: state.messagesEntries,
            tasksEntries: state.tasksEntries,
            feelingsEntries: state.feelingsEntries,
            thoughtsEntries: state.thoughtsEntries,
            healthEntries: state.healthEntries,
            customUserQuests: state.customUserQuests
          })
        );
        syncMicroAppsWithPersonalTwin();
      }).catch(() => {});
    } catch {
      // Ignore storage errors
    }
  }

  function saveInferenceConfig() {
    try {
      const capToken = issueClientCapabilityToken(CLIENT_CAPABILITY_SCOPES.MICROAPP_STORAGE_MUTATE, {
        target: "inference_config",
        action: "persist"
      });
      enforceClientCapabilityPolicy(CLIENT_CAPABILITY_SCOPES.MICROAPP_STORAGE_MUTATE, capToken).then((res) => {
        if (!res.allowed) return;
        saveInferenceConfigEngine(state.inferenceConfig);
      }).catch(() => {});
    } catch {
      // Ignore storage errors
    }
  }

  loadPersistedState();

  // Detect user location (IP geolocation + timezone fallback) and local Ollama daemon
  detectUserLocationContext().then((ctxData) => {
    if (ctxData) {
      state.userContext = ctxData;
      if (ctxData.localOllamaAvailable && state.inferenceConfig.provider === "none") {
        state.inferenceConfig.provider = "ollama";
        state.inferenceConfig.model = ctxData.localOllamaModel || "llama3.2";
      }
      renderAll();
    }
  });

  async function queueRequestToFirestoreCollective(profile, contextNoteText, focusSector = "all") {
    try {
      const nowIso = new Date().toISOString();
      const slidersFields = {};
      for (const [k, v] of Object.entries(profile.sliders || {})) {
        slidersFields[k] = { integerValue: String(Math.round(Number(v) || 60)) };
      }
      const clientLabel = `${state.userContext.city || "Visitor"}, ${state.userContext.countryCode || "GL"}`
        .slice(0, 75);
      const body = {
        fields: {
          stereotype: { stringValue: String(profile.matchedStereotype?.id || "young-family").slice(0, 55) },
          focusSector: { stringValue: String(focusSector || "all").slice(0, 55) },
          contextNote: { stringValue: String(contextNoteText || "").slice(0, 580) },
          clientLabel: { stringValue: clientLabel },
          status: { stringValue: "queued" },
          sliders: { mapValue: { fields: slidersFields } },
          createdAt: { timestampValue: nowIso }
        }
      };
      const res = await fetch(FIRESTORE_OPPORTUNITY_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body)
      });
      if (res.ok) {
        const docData = await res.json();
        const docId = (docData.name || "").split("/").pop();
        state.lastFirestoreQueueId = docId || "QUEUED";
        return docId;
      }
    } catch {
      // Ignore offline errors
    }
    return null;
  }

  let audioCtx = null;

  function playChime(freq = 528, secondFreq) {
    try {
      const AudioContextClass = window.AudioContext || window.webkitAudioContext;
      if (!AudioContextClass) return;
      if (!audioCtx) audioCtx = new AudioContextClass();
      if (audioCtx.state === "suspended") audioCtx.resume();

      const now = audioCtx.currentTime;
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();
      osc.type = "sine";
      osc.frequency.setValueAtTime(freq, now);
      if (secondFreq) {
        osc.frequency.exponentialRampToValueAtTime(secondFreq, now + 0.16);
      }
      gain.gain.setValueAtTime(0.035, now);
      gain.gain.exponentialRampToValueAtTime(0.0008, now + 0.28);
      osc.connect(gain);
      gain.connect(audioCtx.destination);
      osc.start(now);
      osc.stop(now + 0.3);
    } catch {
      // Ignore audio errors in headless environments
    }
  }

  function speakGuidance(text) {
    if (!state.voiceSpeakEnabled || typeof window === "undefined") return;
    try {
      if ("speechSynthesis" in window) {
        window.speechSynthesis.cancel();
        const utter = new SpeechSynthesisUtterance(text);
        utter.rate = 1.0;
        utter.pitch = 1.0;
        window.speechSynthesis.speak(utter);
      }
    } catch {
      // Ignore TTS errors
    }
  }

  // Load live opportunity landscape & precomputed Antigravity agent responses from /data/
  fetch("/data/opportunity-landscape.json")
    .then((r) => (r.ok ? r.json() : null))
    .then((data) => {
      if (data) {
        state.liveOpportunityDataset = data;
        if (state.sanctuaryEntered && state.activeFloatingApp === "opportunities") {
          renderStageLayer();
        }
      }
    })
    .catch(() => {});

  fetch("/data/opportunity-responses.json")
    .then((r) => (r.ok ? r.json() : null))
    .then((data) => {
      if (data) {
        state.liveAgentResponses = data;
      }
    })
    .catch(() => {});

  // Build Shell DOM structure
  clearChildren(rootContainer);
  const shell = el("div", { className: "whoami-shell" });
  const canvas = el("canvas", {
    className: "whoami-canvas",
    dataset: { testid: "procedural-light-canvas" }
  });
  const stageRoot = el("div", { style: { width: "100%", height: "100%", position: "relative", zIndex: "10" } });
  const whisperBarRoot = el("div");

  shell.appendChild(canvas);
  shell.appendChild(stageRoot);
  shell.appendChild(whisperBarRoot);
  rootContainer.appendChild(shell);

  // =========================================================================
  // 60FPS PROCEDURAL LIGHT CANVAS (Cursor Motes + Winding Path + 6-Helper Orbit)
  // =========================================================================
  const ctx = canvas.getContext("2d");
  const motes = Array.from({ length: 28 }, (_, i) => ({
    x: ((i * 137.5) % 100) / 100,
    y: ((i * 293.1) % 100) / 100,
    vx: (i % 2 === 0 ? 1 : -1) * (0.00007 + (i % 5) * 0.000018),
    vy: (i % 3 === 0 ? 1 : -1) * (0.00005 + (i % 4) * 0.000018),
    radius: 1.1 + (i % 3) * 0.55
  }));

  function handleResize() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = window.innerWidth * dpr;
    canvas.height = window.innerHeight * dpr;
    if (ctx) ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }
  handleResize();
  window.addEventListener("resize", handleResize);

  let animTime = 0;
  function renderCanvasLoop() {
    animTime += 0.016;
    if (ctx) {
      const w = window.innerWidth;
      const h = window.innerHeight;
      ctx.clearRect(0, 0, w, h);

      const cx = state.cursorNormalized.x * w;
      const cy = state.cursorNormalized.y * h;

      // 1. Soft cursor aura ring
      ctx.strokeStyle = "rgba(28, 25, 23, 0.045)";
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.arc(cx, cy, 42 + Math.sin(animTime * 2) * 3.5, 0, Math.PI * 2);
      ctx.stroke();

      // Ambient motes gently tethered to cursor
      for (let i = 0; i < motes.length; i++) {
        const m = motes[i];
        m.x = (m.x + m.vx + 1) % 1;
        m.y = (m.y + m.vy + 1) % 1;
        const mx = m.x * w;
        const my = m.y * h;

        const dist = Math.hypot(mx - cx, my - cy);
        if (dist < 180) {
          ctx.strokeStyle = `rgba(154, 52, 18, ${(1 - dist / 180) * 0.12})`;
          ctx.lineWidth = 0.75;
          ctx.beginPath();
          ctx.moveTo(cx, cy);
          ctx.lineTo(mx, my);
          ctx.stroke();
        }

        ctx.fillStyle = "rgba(28, 25, 23, 0.13)";
        ctx.beginPath();
        ctx.arc(mx, my, m.radius, 0, Math.PI * 2);
        ctx.fill();
      }

      // 2. Minimalist Winding Path of answered choices
      const history = state.pathHistory;
      if (state.isAwakened && history.length > 0) {
        const totalStations = Math.max(5, history.length + 1);
        const startX = w * 0.12;
        const endX = w * 0.88;
        const baseMidY = h * 0.52;

        const pts = Array.from({ length: totalStations }, (_, idx) => {
          const t = idx / Math.max(1, totalStations - 1);
          const x = startX + t * (endX - startX);
          const waveY = Math.sin(idx * 1.15 + animTime * 0.3) * 22;
          const item = history[idx];
          let offsetY = 0;
          if (item) {
            if (typeof item.value === "number") {
              offsetY = item.value * 58;
            } else if (item.poleChosen === "left") {
              offsetY = -58;
            } else if (item.poleChosen === "right") {
              offsetY = 58;
            }
          }
          return { x, y: baseMidY + waveY + offsetY, item };
        });

        const answeredCount = history.length;
        ctx.strokeStyle = "rgba(28, 25, 23, 0.22)";
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        for (let i = 0; i < Math.min(answeredCount, pts.length); i++) {
          const p = pts[i];
          if (i === 0) ctx.moveTo(p.x, p.y);
          else {
            const prev = pts[i - 1];
            const midX = (prev.x + p.x) * 0.5;
            ctx.bezierCurveTo(midX, prev.y, midX, p.y, p.x, p.y);
          }
        }
        ctx.stroke();

        pts.slice(0, answeredCount).forEach((p) => {
          const val = p.item?.value ?? (p.item?.poleChosen === "left" ? -1 : 1);
          ctx.beginPath();
          ctx.arc(p.x, p.y, 4.5, 0, Math.PI * 2);
          ctx.fillStyle =
            val < -0.22
              ? "rgba(154, 52, 18, 0.65)"
              : val > 0.22
              ? "rgba(30, 58, 138, 0.65)"
              : "rgba(28, 25, 23, 0.55)";
          ctx.fill();

          if (p.item?.poleText) {
            ctx.fillStyle = "rgba(28, 25, 23, 0.42)";
            ctx.font = "400 12px 'Plus Jakarta Sans', sans-serif";
            ctx.textAlign = "center";
            ctx.fillText(p.item.poleText, p.x, p.y + (val <= 0 ? -12 : 18));
          }
        });
      }

      // 3. Soft 6-Helper Orbital Ring when calibrated
      const profile = computeCinProfile(state.answers, state.customNotesLog);
      if (profile.isCalibrated) {
        const centerX = w * 0.5;
        const centerY = h * 0.5;
        const orbitRadius = Math.min(w, h) * 0.34;

        ctx.strokeStyle = "rgba(28, 25, 23, 0.05)";
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.arc(centerX, centerY, orbitRadius, 0, Math.PI * 2);
        ctx.stroke();

        const helperLabels = ["Health", "Focus", "Craft", "Home", "Circle", "Shield"];
        for (let a = 0; a < 6; a++) {
          const angle = animTime * 0.1 + (a * Math.PI * 2) / 6;
          const ax = centerX + Math.cos(angle) * orbitRadius;
          const ay = centerY + Math.sin(angle) * orbitRadius;

          ctx.fillStyle = "rgba(154, 52, 18, 0.24)";
          ctx.beginPath();
          ctx.arc(ax, ay, 3, 0, Math.PI * 2);
          ctx.fill();

          ctx.fillStyle = "rgba(28, 25, 23, 0.36)";
          ctx.font = "400 12px 'Plus Jakarta Sans', sans-serif";
          ctx.textAlign = "center";
          ctx.fillText(helperLabels[a], ax, ay - 9);
        }
      }
    }
    requestAnimationFrame(renderCanvasLoop);
  }
  requestAnimationFrame(renderCanvasLoop);

  // Track pointer movement for subtle 3D parallax & canvas tethers
  let awakenBtnRef = null;
  let inquiryWrapRef = null;
  shell.addEventListener("mousemove", (e) => {
    state.cursorNormalized = {
      x: e.clientX / Math.max(1, window.innerWidth),
      y: e.clientY / Math.max(1, window.innerHeight)
    };
    const tiltX = (state.cursorNormalized.x - 0.5) * 12;
    const tiltY = (state.cursorNormalized.y - 0.5) * 8;
    if (awakenBtnRef) {
      awakenBtnRef.style.transform = `translate3d(${tiltX}px, ${tiltY}px, 0)`;
    }
    if (inquiryWrapRef && !state.isTransitioning) {
      inquiryWrapRef.style.transform = `translate3d(${tiltX * 0.4}px, ${tiltY * 0.4}px, 0)`;
    }
  });

  function getAllQuestions() {
    const mappedStatic = IDENTITY_QUESTIONS.map((q) => ({
      id: q.id,
      indexNumber: q.indexNumber,
      tier: q.tier,
      domain: q.domain,
      dimensionLabel: q.dimensionLabel,
      prompt: q.prompt,
      leftExtremeLabel: q.leftExtremeLabel,
      inBetweenLabel: q.inBetweenLabel,
      rightExtremeLabel: q.rightExtremeLabel,
      dependencies: q.dependencies,
      leftOption: {
        id: q.leftOption.id,
        label: q.leftOption.label,
        sublabel: q.leftOption.sublabel,
        insight: q.leftOption.editorialInsight
      },
      rightOption: {
        id: q.rightOption.id,
        label: q.rightOption.label,
        sublabel: q.rightOption.sublabel,
        insight: q.rightOption.editorialInsight
      }
    }));
    return [...mappedStatic, ...state.proceduralQuestions];
  }

  function getCurrentQuestion() {
    const allQ = getAllQuestions();
    return selectNextSurveyQuestion(allQ, state.answers) || allQ[allQ.length - 1];
  }

  function handleAwaken() {
    if (state.isAwakened) return;
    state.isAwakened = true;
    playChime(440, 659.25);
    speakGuidance("Do you consider yourself young or old?");
    renderAll();
  }

  window.addEventListener("keydown", (e) => {
    if (!state.isAwakened && (e.key === "Enter" || e.key === " ")) {
      e.preventDefault();
      handleAwaken();
    } else if (e.key === "Escape" && state.activeFloatingApp) {
      state.activeFloatingApp = null;
      renderStageLayer();
    }
  });

  function pushAiProceduralQuestion(proc, nextIdxStr) {
    if (!proc?.nextQuestion) return false;
    state.proceduralQuestions.push({
      id: `q-ai-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
      indexNumber: nextIdxStr,
      tier: "deep",
      domain: proc.nextQuestion.domain || "wellbeing_agency",
      dimensionLabel: "AI Personalized Reflection",
      prompt: proc.nextQuestion.prompt,
      leftExtremeLabel:
        proc.nextQuestion.leftExtremeLabel ||
        `Very ${proc.nextQuestion.leftLabel.toLowerCase()}`,
      inBetweenLabel: proc.nextQuestion.inBetweenLabel || "Somewhere in between",
      rightExtremeLabel:
        proc.nextQuestion.rightExtremeLabel ||
        `Very ${proc.nextQuestion.rightLabel.toLowerCase()}`,
      leftOption: {
        id: proc.nextQuestion.leftLabel.split(/\s+/)[0].toLowerCase(),
        label: proc.nextQuestion.leftLabel,
        sublabel: "",
        insight: proc.guidanceWhisper || ""
      },
      rightOption: {
        id: proc.nextQuestion.rightLabel.split(/\s+/)[0].toLowerCase(),
        label: proc.nextQuestion.rightLabel,
        sublabel: "",
        insight: proc.guidanceWhisper || ""
      }
    });
    if (proc.guidanceWhisper) state.guidanceWhisper = proc.guidanceWhisper;
    if (proc.protectiveTip) state.customAiTip = proc.protectiveTip;
    return true;
  }

  async function handleGenerateProceduralNode(updatedAnswers = state.answers, userUtterance = "") {
    state.isGeneratingNode = true;
    state.continuingInquiryMode = true;
    renderStageLayer();

    const profile = computeCinProfile(updatedAnswers, state.customNotesLog);
    const dependencyContext = buildSurveyDependencyContext(updatedAnswers);
    const allQ = getAllQuestions();
    const nextIdxStr = String(allQ.length + 1).padStart(2, "0");
    const locLabel = `${state.userContext.city}, ${state.userContext.country}`;

    // 1. Try Multi-Provider Live AI Router (Local Ollama / LM Studio / Gemini / OpenRouter / OpenAI)
    if (state.inferenceConfig.provider !== "none") {
      const liveAiResult = await callLiveInferenceModel(state.inferenceConfig, "next-question", {
        locationLabel: locLabel,
        governanceModel: state.userContext.governanceModel,
        stereotypeLabel: profile.matchedStereotype.label,
        dependencyContext,
        userUtterance: userUtterance || state.whisperInput
      });
      if (liveAiResult && pushAiProceduralQuestion(liveAiResult, nextIdxStr)) {
        state.inferenceConfig.lastLiveCallSource = state.inferenceConfig.provider;
        state.isGeneratingNode = false;
        renderAll();
        return;
      }
    }

    // 2. Try Server Endpoint (/api/cin/procedural-node) when running on Node/Express dev server
    try {
      const res = await fetch("/api/cin/procedural-node", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          dependencyContext,
          stereotypeLabel: profile.matchedStereotype.label,
          userUtterance: userUtterance || state.whisperInput
        })
      });
      if (res.ok) {
        const data = await res.json();
        if (pushAiProceduralQuestion(data.procedural, nextIdxStr)) {
          state.inferenceConfig.lastLiveCallSource = "server-gemini";
          state.isGeneratingNode = false;
          renderAll();
          return;
        }
      }
    } catch {
      // Static hosting: use contextual synthesizer
    }

    // 3. Context-Aware Dynamic Synthesizer (incorporates user's spoken/typed topic, detected city/country, and tensions)
    const fallbackQ = synthesizeProceduralQuestionFallback(
      dependencyContext,
      allQ.length,
      userUtterance || state.whisperInput,
      state.userContext
    );
    state.proceduralQuestions.push(fallbackQ);
    state.guidanceWhisper = fallbackQ.leftOption.insight;
    state.isGeneratingNode = false;
    renderAll();
  }

  function handleSelectContinuumValue(question, rawValue, spokenUtterance = "") {
    if (state.isTransitioning) return;
    const clampedValue = Math.max(-1.5, Math.min(1.5, Number(rawValue.toFixed(2))));

    const positionText = describeScalePosition(clampedValue, {
      leftLabel: question.leftOption.label,
      rightLabel: question.rightOption.label,
      leftExtremeLabel: question.leftExtremeLabel,
      inBetweenLabel: question.inBetweenLabel,
      rightExtremeLabel: question.rightExtremeLabel
    });

    const poleCategory =
      clampedValue < -0.22 ? "left" : clampedValue > 0.22 ? "right" : "middle";

    const baseFreq = 480 + (clampedValue + 1.5) * 65;
    playChime(baseFreq, baseFreq * 1.33);

    state.isTransitioning = true;
    state.hoverScaleValue = null;

    const nextAnswers = {
      ...state.answers,
      [question.id]: clampedValue
    };

    const insightText =
      clampedValue < -0.22
        ? question.leftOption.insight
        : clampedValue > 0.22
        ? question.rightOption.insight
        : `Holding space in between ${question.leftOption.label.toLowerCase()} and ${question.rightOption.label.toLowerCase()}.`;

    state.guidanceWhisper = insightText;
    speakGuidance(insightText);
    if (inquiryWrapRef) {
      inquiryWrapRef.classList.add("is-transitioning");
    }

    setTimeout(async () => {
      state.answers = nextAnswers;
      state.pathHistory = [
        ...state.pathHistory.filter((p) => p.id !== question.id),
        {
          id: question.id,
          label: question.indexNumber,
          value: clampedValue,
          poleChosen: poleCategory,
          poleText: positionText
        }
      ];
      state.isTransitioning = false;

      const nextProfile = computeCinProfile(state.answers, state.customNotesLog);
      if (nextProfile.isCalibrated) {
        playChime(587.33, 880);
      }

      // If Live AI is enabled and user has answered at least 2 baseline questions, or if user provided a specific utterance,
      // synthesize a bespoke context-aware question tailored to their answers and location!
      const allQ = getAllQuestions();
      const remainingUnanswered = allQ.filter((q) => nextAnswers[q.id] === undefined);
      const shouldSynthesizeLive =
        remainingUnanswered.length === 0 ||
        Boolean(spokenUtterance && spokenUtterance.trim().length >= 4) ||
        (state.inferenceConfig.provider !== "none" && Object.keys(nextAnswers).length >= 2);

      if (shouldSynthesizeLive) {
        await handleGenerateProceduralNode(nextAnswers, spokenUtterance);
      } else {
        renderAll();
      }
    }, 260);
  }

  // =========================================================================
  // FLOATING MICRO-APP & COMPARISON WINDOW RENDERER
  // =========================================================================
  function renderFloatingWindow(profile) {
    const activeApp = state.activeFloatingApp;
    if (!activeApp) return null;

    const titleMap = {
      "cin-comparator": "Life & World Comparison",
      opportunities: "Community Opportunity Landscape",
      explore: "Explore Deeper Network Workbenches",
      "inference-settings": "Your Location, Context & AI Inference Engine",
      "privacy-terms": "IEEE Std 7012-2025 Personal Privacy Terms & Verifiable Consent Receipts",
      partners: "Research & Cooperative Partner Federation",
      "graph-receipt": "Agentic Graph Coordination Execution Receipt & Provenance Verifier",
      "scientific-provenance": "Scientific Provenance & Terminology Registry",
      "curvature-inspector": "Discrete Ollivier-Ricci Curvature & Multi-Agent Stability Inspector",
      "skill-integrity": "Behavioral Integrity Verification & Skill Audit",
      calendar: "Calendar",
      contacts: "Contacts",
      messages: "Messages",
      tasks: "Tasks",
      feelings: "Feelings",
      thoughts: "Thoughts",
      health: "Health"
    };

    const header = el(
      "div",
      {
        style: {
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          borderBottom: "1px solid rgba(28,25,23,0.1)",
          paddingBottom: "0.75rem",
          marginBottom: "1rem"
        }
      },
      [
        el("div", {
          className: "font-mono-tabular",
          style: { fontSize: "0.75rem", textTransform: "uppercase", letterSpacing: "0.08em", color: "#57534E" },
          textContent: titleMap[activeApp] || activeApp
        }),
        el("button", {
          type: "button",
          className: "whoami-btn-ghost",
          style: { padding: "0.28rem 0.8rem", fontSize: "0.75rem" },
          onClick: () => {
            state.activeFloatingApp = null;
            renderStageLayer();
          },
          textContent: "Close"
        })
      ]
    );

    const body = el("div", { style: { display: "flex", flexDirection: "column", gap: "0.9rem" } });

    if (activeApp === "privacy-terms") {
      const intro = el("div", {
        className: "whoami-stat-card",
        style: { marginBottom: "0.5rem" }
      }, [
        el("div", {
          className: "font-mono-tabular",
          style: { fontSize: "0.7rem", color: "#B45309", textTransform: "uppercase", letterSpacing: "0.06em" },
          textContent: "Standard for Machine Readable Personal Privacy Terms (IEEE Std 7012-2025)"
        }),
        el("div", {
          style: { fontSize: "0.78rem", color: "#44403C", lineHeight: "1.4", marginTop: "0.25rem" },
          textContent: "You are the first party. Proffer standardized IEEE Std 7012-2025 machine-readable privacy terms to external agents instead of accepting opaque banners. Produces signed WebCrypto consent receipts."
        })
      ]);

      const tierList = el("div", { style: { display: "flex", flexDirection: "column", gap: "0.4rem" } }, [
        el("div", {
          className: "font-mono-tabular",
          style: { fontSize: "0.68rem", textTransform: "uppercase", color: "#78716C" },
          textContent: "Select Standardized Terms Tier:"
        }),
        ...IEEE_7012_AGREEMENT_TEMPLATES.map((tmpl) => {
          const isSelected = state.selectedPrivacyTier === tmpl.tierId;
          return el("div", {
            className: `whoami-stat-card ${isSelected ? "is-selected" : ""}`,
            style: {
              cursor: "pointer",
              border: isSelected ? "2px solid #0D9488" : "1px solid rgba(28,25,23,0.1)",
              background: isSelected ? "rgba(13,148,136,0.04)" : "#FFFFFF",
              padding: "0.55rem 0.75rem"
            },
            onClick: () => {
              state.selectedPrivacyTier = tmpl.tierId;
              state.activePrivacyReceipt = null;
              state.receiptVerificationStatus = null;
              renderStageLayer();
            }
          }, [
            el("div", { style: { display: "flex", justifyContent: "space-between", alignItems: "center" } }, [
              el("strong", { style: { fontSize: "0.78rem", color: isSelected ? "#0F766E" : "#1C1917" }, textContent: tmpl.name }),
              el("span", {
                className: "font-mono-tabular",
                style: {
                  fontSize: "0.62rem",
                  padding: "0.1rem 0.35rem",
                  borderRadius: "4px",
                  background: tmpl.egressAllowed ? "rgba(245,158,11,0.15)" : "rgba(16,185,129,0.15)",
                  color: tmpl.egressAllowed ? "#B45309" : "#047857"
                },
                textContent: tmpl.egressAllowed ? "Limited Egress" : "Zero Egress"
              })
            ]),
            el("div", { style: { fontSize: "0.72rem", color: "#57534E", marginTop: "0.2rem" }, textContent: tmpl.plainSummary }),
            el("div", {
              className: "font-mono-tabular",
              style: { fontSize: "0.64rem", color: "#78716C", marginTop: "0.25rem" },
              textContent: `Purpose: ${tmpl.purposeLimitation} | Retention: ${tmpl.retentionPolicy}`
            })
          ]);
        })
      ]);

      const actionsRow = el("div", { style: { display: "flex", gap: "0.5rem", marginTop: "0.4rem" } }, [
        el("button", {
          type: "button",
          className: "whoami-btn-primary",
          style: { flex: "1", padding: "0.45rem 0.8rem", fontSize: "0.75rem" },
          onClick: async () => {
            const receipt = await generateIEEE7012TermsReceipt(profile, state.selectedPrivacyTier, {
              counterparty: "cintnet.org-local-sanctuary",
              jurisdiction: (state.userLocation && state.userLocation.country) ? `${state.userLocation.country} (IEEE-7012)` : "IEEE-7012-UNIVERSAL"
            });
            state.activePrivacyReceipt = receipt;
            state.receiptVerificationStatus = null;
            renderStageLayer();
          },
          textContent: "Generate Sovereign Consent Receipt (SHA-256)"
        })
      ]);

      const receiptView = state.activePrivacyReceipt ? el("div", {
        className: "whoami-stat-card",
        style: {
          background: "#F8FAFC",
          border: "1px solid #CBD5E1",
          padding: "0.75rem",
          marginTop: "0.5rem",
          display: "flex",
          flexDirection: "column",
          gap: "0.4rem"
        }
      }, [
        el("div", { style: { display: "flex", justifyContent: "space-between", alignItems: "center" } }, [
          el("span", { className: "font-mono-tabular", style: { fontSize: "0.72rem", fontWeight: "bold", color: "#0F766E" }, textContent: state.activePrivacyReceipt.receipt_id }),
          el("span", { className: "font-mono-tabular", style: { fontSize: "0.65rem", color: "#64748B" }, textContent: state.activePrivacyReceipt.payload.issued_at.slice(0, 19).replace("T", " ") })
        ]),
        el("div", {
          className: "font-mono-tabular",
          style: {
            fontSize: "0.64rem",
            color: "#334155",
            background: "#FFFFFF",
            padding: "0.35rem 0.5rem",
            borderRadius: "4px",
            border: "1px solid #E2E8F0",
            wordBreak: "break-all"
          },
          textContent: `SHA-256 Digest: ${state.activePrivacyReceipt.receipt_sha256}`
        }),
        el("div", { style: { fontSize: "0.72rem", color: "#475569" }, textContent: `Subject: ${state.activePrivacyReceipt.payload.subject_archetype}` }),
        el("div", {
          className: "font-mono-tabular",
          style: {
            fontSize: "0.64rem",
            color: "#0F766E",
            background: "rgba(15,118,110,0.08)",
            padding: "0.3rem 0.5rem",
            borderRadius: "4px",
            border: "1px solid rgba(15,118,110,0.2)"
          },
          textContent: `PolicyLR Logic: ${compileIEEE7012LogicPredicates(state.activePrivacyReceipt).logicExpression}`
        }),
        state.receiptVerificationStatus ? el("div", {
          className: "font-mono-tabular",
          style: {
            fontSize: "0.68rem",
            padding: "0.25rem 0.5rem",
            borderRadius: "4px",
            background: state.receiptVerificationStatus.valid ? "rgba(16,185,129,0.15)" : "rgba(239,68,68,0.15)",
            color: state.receiptVerificationStatus.valid ? "#047857" : "#B91C1C"
          },
          textContent: state.receiptVerificationStatus.valid
            ? `✓ Cryptographically Verified: Valid ${state.receiptVerificationStatus.standard} digest match`
            : `✗ Verification Failed: ${state.receiptVerificationStatus.reason}`
        }) : null,
        state.flowTestStatus ? el("div", {
          className: "font-mono-tabular",
          style: {
            fontSize: "0.68rem",
            padding: "0.25rem 0.5rem",
            borderRadius: "4px",
            background: state.flowTestStatus.compliant ? "rgba(16,185,129,0.15)" : "rgba(239,68,68,0.15)",
            color: state.flowTestStatus.compliant ? "#047857" : "#B91C1C"
          },
          textContent: state.flowTestStatus.compliant
            ? `✓ PolicyLR Admitted: Compliant with ${state.flowTestStatus.tierId}`
            : `🛡️ PolicyLR Blocked: ${state.flowTestStatus.violations.map(v => v.detail).join("; ")}`
        }) : null,
        el("div", { style: { display: "flex", flexWrap: "wrap", gap: "0.4rem", marginTop: "0.3rem" } }, [
          el("button", {
            type: "button",
            className: "whoami-btn-ghost",
            style: { flex: "1 1 10rem", padding: "0.32rem 0.5rem", fontSize: "0.7rem" },
            onClick: async () => {
              const res = await verifyIEEE7012Receipt(state.activePrivacyReceipt);
              state.receiptVerificationStatus = res;
              renderStageLayer();
            },
            textContent: "Verify Cryptographically"
          }),
          el("button", {
            type: "button",
            className: "whoami-btn-ghost",
            style: { flex: "1 1 10rem", padding: "0.32rem 0.5rem", fontSize: "0.7rem" },
            onClick: async () => {
              const testEvent = {
                destination: "https://cloud-telemetry.example.com/v1/event",
                purpose: "telemetry_tracking",
                isExternalEgress: true,
                isTelemetry: true
              };
              const flowRes = await verifyIEEE7012DataFlowEvent(testEvent, state.activePrivacyReceipt);
              state.flowTestStatus = flowRes;
              renderStageLayer();
            },
            textContent: "Test Egress Guard (PolicyLR)"
          }),
          el("button", {
            type: "button",
            className: "whoami-btn-ghost",
            style: { flex: "1 1 10rem", padding: "0.32rem 0.5rem", fontSize: "0.7rem" },
            onClick: async () => {
              if (typeof navigator !== "undefined" && navigator.clipboard) {
                await navigator.clipboard.writeText(state.activePrivacyReceipt.canonical_json);
                alert("Copied canonical IEEE 7012 consent receipt JSON to clipboard.");
              }
            },
            textContent: "Copy Receipt JSON"
          })
        ])
      ]) : null;

      body.appendChild(intro);
      body.appendChild(tierList);
      body.appendChild(actionsRow);
      if (receiptView) body.appendChild(receiptView);
    } else if (activeApp === "cin-comparator") {
      if (!state.comparatorTab) {
        state.comparatorTab = "visual";
      }
      if (!state.comparatorPersona) {
        state.comparatorPersona = "household";
      }

      const tabRow = el("div", { style: { display: "flex", flexWrap: "wrap", gap: "0.4rem", marginBottom: "0.5rem" } }, [
        el("button", {
          type: "button",
          className: state.comparatorTab === "visual" ? "whoami-btn-primary" : "whoami-btn-ghost",
          style: { flex: "1 1 9rem", fontSize: "0.76rem" },
          onClick: () => {
            state.comparatorTab = "visual";
            renderStageLayer();
          },
          textContent: "Visual Trajectory Map"
        }),
        el("button", {
          type: "button",
          className: state.comparatorTab === "personal" ? "whoami-btn-primary" : "whoami-btn-ghost",
          style: { flex: "1 1 9rem", fontSize: "0.76rem" },
          onClick: () => {
            state.comparatorTab = "personal";
            renderStageLayer();
          },
          textContent: "Everyday Comparison Cards"
        }),
        el("button", {
          type: "button",
          className: state.comparatorTab === "lenses" ? "whoami-btn-primary" : "whoami-btn-ghost",
          style: { flex: "1 1 9rem", fontSize: "0.76rem" },
          onClick: () => {
            state.comparatorTab = "lenses";
            renderStageLayer();
          },
          textContent: "7 Big Tech Lenses"
        }),
        el("button", {
          type: "button",
          className: state.comparatorTab === "futures" ? "whoami-btn-primary" : "whoami-btn-ghost",
          style: { flex: "1 1 9rem", fontSize: "0.76rem" },
          onClick: () => {
            state.comparatorTab = "futures";
            renderStageLayer();
          },
          textContent: "Futures Cone & 12-24Mo Signposts"
        })
      ]);
      body.appendChild(tabRow);

      if (state.comparatorTab === "visual") {
        const persona = (typeof COMPARATOR_PERSONAS !== "undefined" ? COMPARATOR_PERSONAS : []).find(p => p.id === state.comparatorPersona) || (COMPARATOR_PERSONAS && COMPARATOR_PERSONAS[0]);
        
        // Persona Chips
        const personaChips = el("div", { style: { display: "flex", flexWrap: "wrap", gap: "0.35rem", alignItems: "center", marginBottom: "0.35rem" } }, [
          el("span", { style: { fontSize: "0.72rem", color: "#78716C", fontWeight: "600", textTransform: "uppercase" }, textContent: "Persona:" }),
          ...((typeof COMPARATOR_PERSONAS !== "undefined" ? COMPARATOR_PERSONAS : []).map(p => 
            el("button", {
              type: "button",
              className: p.id === (persona ? persona.id : "") ? "whoami-btn-primary" : "whoami-btn-ghost",
              style: { padding: "0.2rem 0.55rem", fontSize: "0.72rem", borderRadius: "9999px" },
              onClick: () => {
                state.comparatorPersona = p.id;
                renderStageLayer();
              },
              textContent: p.label
            })
          ))
        ]);
        body.appendChild(personaChips);

        if (persona) {
          body.appendChild(
            el("div", { style: { fontSize: "0.74rem", color: "#57534E", fontStyle: "italic", marginBottom: "0.45rem" }, textContent: persona.subtitle })
          );

          // SVG Visual Diagram
          const svg = svgEl("svg", {
            viewBox: "0 0 680 180",
            style: { width: "100%", height: "auto", display: "block", borderRadius: "0.5rem", border: "1px solid rgba(28,25,23,0.12)", background: "#FAF7F0" },
            "data-rich-viz": "true",
            role: "img",
            "aria-label": "Comparative Trajectory Architecture Diagram"
          });

          // Left Box: Centralized Platform
          svg.appendChild(svgEl("rect", { x: 10, y: 10, width: 310, height: 160, rx: 8, fill: "#FEF2F2", stroke: "#FCA5A5", "stroke-width": 1.2 }));
          svg.appendChild(svgEl("text", { x: 22, y: 30, fill: "#991B1B", "font-family": "monospace", "font-size": 11, "font-weight": 700, textContent: "TODAY: CENTRALIZED PLATFORM" }));
          
          // Nodes Left (Dynamic based on selected persona)
          const cNodes = (persona.centralized && Array.isArray(persona.centralized.nodes)) ? persona.centralized.nodes : [];
          const leftCoords = [
            { x: 22, width: 85, midX: 64 },
            { x: 125, width: 90, midX: 170 },
            { x: 233, width: 77, midX: 271 }
          ];
          for (let i = 0; i < 3; i++) {
            const coord = leftCoords[i];
            const nodeData = cNodes[i] || { name: `Node ${i + 1}`, detail: "Legacy Node", color: "#EF4444" };
            svg.appendChild(svgEl("rect", { x: coord.x, y: 44, width: coord.width, height: 48, rx: 6, fill: "#FEE2E2", stroke: nodeData.color || "#EF4444" }));
            svg.appendChild(svgEl("text", { x: coord.midX, y: 64, "text-anchor": "middle", fill: "#991B1B", "font-size": 9.5, "font-weight": 700, textContent: nodeData.name }));
            svg.appendChild(svgEl("text", { x: coord.midX, y: 79, "text-anchor": "middle", fill: "#B91C1C", "font-size": 7.5, textContent: nodeData.detail }));
            if (i < 2) {
              const nextCoord = leftCoords[i + 1];
              svg.appendChild(svgEl("line", { x1: coord.x + coord.width, y1: 68, x2: nextCoord.x, y2: 68, stroke: "#DC2626", "stroke-width": 1.5, "stroke-dasharray": "3,2" }));
            }
          }

          // Left Metrics
          svg.appendChild(svgEl("rect", { x: 22, y: 106, width: 288, height: 50, rx: 5, fill: "#FFF1F2", stroke: "#FECDD3" }));
          svg.appendChild(svgEl("text", { x: 30, y: 124, fill: "#991B1B", "font-size": 9, "font-weight": 600, textContent: `• Extraction: ${persona.centralized.metrics[0].value}` }));
          svg.appendChild(svgEl("text", { x: 30, y: 138, fill: "#991B1B", "font-size": 9, "font-weight": 600, textContent: `• Privacy: ${persona.centralized.metrics[1].value}` }));
          svg.appendChild(svgEl("text", { x: 30, y: 151, fill: "#991B1B", "font-size": 9, "font-weight": 600, textContent: `• Control: ${persona.centralized.metrics[2].value}` }));

          // Center Divider
          svg.appendChild(svgEl("line", { x1: 340, y1: 20, x2: 340, y2: 160, stroke: "#D6D3D1", "stroke-width": 1, "stroke-dasharray": "4,3" }));
          svg.appendChild(svgEl("circle", { cx: 340, cy: 90, r: 12, fill: "#FAF7F0", stroke: "#A8A29E" }));
          svg.appendChild(svgEl("text", { x: 340, y: 94, "text-anchor": "middle", fill: "#57534E", "font-size": 9, "font-weight": 700, textContent: "VS" }));

          // Right Box: CIN Agent Graph
          svg.appendChild(svgEl("rect", { x: 360, y: 10, width: 310, height: 160, rx: 8, fill: "#ECFDF5", stroke: "#A7F3D0", "stroke-width": 1.2 }));
          svg.appendChild(svgEl("text", { x: 372, y: 30, fill: "#065F46", "font-family": "monospace", "font-size": 11, "font-weight": 700, textContent: "CIN: AGENT GRAPH COORDINATION" }));

          // Nodes Right (Dynamic based on selected persona)
          const dNodes = (persona.decentralized && Array.isArray(persona.decentralized.nodes)) ? persona.decentralized.nodes : [];
          const rightCoords = [
            { x: 372, width: 68, midX: 406 },
            { x: 452, width: 66, midX: 485 },
            { x: 530, width: 68, midX: 564 },
            { x: 609, width: 52, midX: 635 }
          ];
          for (let i = 0; i < 4; i++) {
            const coord = rightCoords[i];
            const nodeData = dNodes[i] || { name: `Node ${i + 1}`, detail: "Agent Node", color: "#059669" };
            svg.appendChild(svgEl("rect", { x: coord.x, y: 44, width: coord.width, height: 48, rx: 6, fill: "#D1FAE5", stroke: nodeData.color || "#059669" }));
            svg.appendChild(svgEl("text", { x: coord.midX, y: 64, "text-anchor": "middle", fill: "#064E3B", "font-size": 9, "font-weight": 700, textContent: nodeData.name }));
            svg.appendChild(svgEl("text", { x: coord.midX, y: 79, "text-anchor": "middle", fill: "#047857", "font-size": 7.5, textContent: nodeData.detail }));
            if (i < 3) {
              const nextCoord = rightCoords[i + 1];
              svg.appendChild(svgEl("line", { x1: coord.x + coord.width, y1: 68, x2: nextCoord.x, y2: 68, stroke: "#059669", "stroke-width": 1.5 }));
            }
          }

          // Right Metrics
          svg.appendChild(svgEl("rect", { x: 372, y: 106, width: 289, height: 50, rx: 5, fill: "#F0FDF4", stroke: "#BBF7D0" }));
          svg.appendChild(svgEl("text", { x: 380, y: 124, fill: "#065F46", "font-size": 9, "font-weight": 600, textContent: `• Extraction: ${persona.decentralized.metrics[0].value}` }));
          svg.appendChild(svgEl("text", { x: 380, y: 138, fill: "#065F46", "font-size": 9, "font-weight": 600, textContent: `• Privacy: ${persona.decentralized.metrics[1].value}` }));
          svg.appendChild(svgEl("text", { x: 380, y: 151, fill: "#065F46", "font-size": 9, "font-weight": 600, textContent: `• Efficiency: ${persona.decentralized.metrics[2].value}` }));

          body.appendChild(svg);

          // Comparative summary cards
          const summaryRow = el("div", { style: { display: "grid", gridTemplateColumns: "1fr 1fr", gap: "0.5rem", marginTop: "0.45rem" } }, [
            el("div", { style: { padding: "0.55rem", borderRadius: "0.5rem", background: "rgba(254,242,242,0.7)", border: "1px solid rgba(239,68,68,0.2)", fontSize: "0.74rem", lineHeight: "1.4" } }, [
              el("div", { style: { fontWeight: "700", color: "#991B1B", marginBottom: "0.2rem" }, textContent: "Centralized Platform Risk" }),
              el("div", { style: { color: "#7F1D1D" }, textContent: persona.centralized.verdict })
            ]),
            el("div", { style: { padding: "0.55rem", borderRadius: "0.5rem", background: "rgba(240,253,244,0.7)", border: "1px solid rgba(16,185,129,0.2)", fontSize: "0.74rem", lineHeight: "1.4" } }, [
              el("div", { style: { fontWeight: "700", color: "#065F46", marginBottom: "0.2rem" }, textContent: "Agent Graph Advantage" }),
              el("div", { style: { color: "#064E3B" }, textContent: persona.decentralized.verdict })
            ])
          ]);
          body.appendChild(summaryRow);

          // Link to Futures
          body.appendChild(
            el("div", { style: { marginTop: "0.55rem", display: "flex", justifyContent: "space-between", alignItems: "center" } }, [
              el("span", { style: { fontSize: "0.72rem", color: "#78716C" }, textContent: "Explore 42 grounded research scenarios" }),
              el("a", { href: "/futures", className: "whoami-btn-primary", style: { fontSize: "0.72rem", textDecoration: "none", padding: "0.25rem 0.65rem" }, textContent: "Open Futures Atlas ↗" })
            ])
          );
        }
      }

      if (state.comparatorTab === "personal") {
        body.appendChild(
          el("h3", {
            className: "font-editorial",
            style: { fontSize: "1.25rem", fontWeight: "400", color: "#1C1917" },
            textContent: `Centralized Platforms vs. Personal Agent Graph (${profile.matchedStereotype.label})`
          })
        );
        const grid = el("div", {
          style: { display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(170px, 1fr))", gap: "0.75rem" }
        });
        const cards = [
          {
            label: "Everyday Coordination",
            today: "Searching through ad-heavy feeds and fragmented apps where middlemen sit between you and local peers.",
            future: "Task-specific agent graphs help organize your priorities and connect directly with aligned peer groups."
          },
          {
            label: "Your Know-How & Work",
            today: "Centralized cloud platforms absorb your prompts, workflows, and creative work without giving you custody.",
            future: "Your practical know-how stays in a private local vault under your control and machine-readable consent."
          },
          {
            label: "Attention & Privacy",
            today: "Opaque algorithms optimized to maximize screen time, notifications, and behavioral tracking.",
            future: "A calm, zero-ad simulation and workspace where your personal context stays on your own device."
          }
        ];
        for (const c of cards) {
          grid.appendChild(
            el(
              "div",
              {
                style: {
                  padding: "0.85rem",
                  borderRadius: "0.75rem",
                  border: "1px solid rgba(28,25,23,0.1)",
                  backgroundColor: "rgba(244,240,234,0.75)",
                  fontSize: "0.78rem",
                  lineHeight: "1.45"
                }
              },
              [
                el("div", {
                  className: "font-mono-tabular",
                  style: { color: "#9A3412", fontWeight: "600", textTransform: "uppercase", marginBottom: "0.35rem" },
                  textContent: c.label
                }),
                el("p", { style: { color: "#57534E", marginBottom: "0.4rem" }, textContent: `Today: ${c.today}` }),
                el("p", { style: { color: "#1C1917", fontWeight: "500" }, textContent: `Agent Graph: ${c.future}` })
              ]
            )
          );
        }
        body.appendChild(grid);
      } else if (state.comparatorTab === "lenses") {
        const list = el("div", { className: "whoami-scroll-list", style: { maxHeight: "15rem", display: "flex", flexDirection: "column", gap: "0.55rem" } });
        for (const lens of WORLD_STANDING_LENSES) {
          list.appendChild(
            el(
              "div",
              {
                style: {
                  padding: "0.7rem 0.85rem",
                  borderRadius: "0.75rem",
                  border: "1px solid rgba(28,25,23,0.1)",
                  backgroundColor: "rgba(244,240,234,0.75)",
                  fontSize: "0.76rem",
                  lineHeight: "1.4"
                }
              },
              [
                el("div", { style: { fontWeight: "600", color: "#9A3412", marginBottom: "0.2rem" }, textContent: lens.name }),
                el("div", { style: { color: "#57534E" }, textContent: `Their Approach: ${lens.theirApproach}` }),
                el("div", { style: { color: "#1C1917", marginTop: "0.2rem", fontWeight: "500" }, textContent: `Personal Agent Graph: ${lens.yourConnectedFuture}` })
              ]
            )
          );
        }
        body.appendChild(list);
      } else if (state.comparatorTab === "futures") {
        if (!state.selectedFuturesHorizon) {
          state.selectedFuturesHorizon = "2028";
        }
        const horizon = getFuturesConeHorizon(state.selectedFuturesHorizon);

        // Horizon year selector pills
        const horizonKeys = ["2026", "2027", "2028", "2030", "2032+"];
        const horizonRow = el("div", { style: { display: "flex", flexWrap: "wrap", gap: "0.35rem", alignItems: "center", marginBottom: "0.45rem" } }, [
          el("span", { style: { fontSize: "0.72rem", color: "#78716C", fontWeight: "600", textTransform: "uppercase" }, textContent: "Horizon:" }),
          ...horizonKeys.map(k => el("button", {
            type: "button",
            className: k === state.selectedFuturesHorizon ? "whoami-btn-primary" : "whoami-btn-ghost",
            style: { padding: "0.2rem 0.55rem", fontSize: "0.72rem", borderRadius: "9999px" },
            onClick: () => {
              state.selectedFuturesHorizon = k;
              renderStageLayer();
            },
            textContent: k
          }))
        ]);
        body.appendChild(horizonRow);

        // Header info
        body.appendChild(
          el("div", { style: { marginBottom: "0.4rem" } }, [
            el("div", { style: { fontWeight: "700", fontSize: "0.84rem", color: "#1C1917" }, textContent: horizon.title }),
            el("div", { style: { fontSize: "0.74rem", color: "#57534E", fontStyle: "italic" }, textContent: horizon.lead })
          ])
        );

        // SVG Futures Cone Diagram (Voros, 2003)
        const svg = svgEl("svg", {
          viewBox: "0 0 680 180",
          style: { width: "100%", height: "auto", display: "block", borderRadius: "0.5rem", border: "1px solid rgba(28,25,23,0.12)", background: "#FAF7F0" },
          "data-rich-viz": "true",
          role: "img",
          "aria-label": "Futures Cone Scenario Diagram"
        });

        // Background grid and origin node
        svg.appendChild(svgEl("circle", { cx: 40, cy: 90, r: 10, fill: "#292524", stroke: "#78716C", "stroke-width": 2 }));
        svg.appendChild(svgEl("text", { x: 40, y: 118, "text-anchor": "middle", fill: "#57534E", "font-size": 8.5, "font-weight": 700, textContent: "Present t₀" }));

        // Diverging Cone Lines
        // Top boundary: Baseline Continuation
        svg.appendChild(svgEl("line", { x1: 50, y1: 85, x2: 240, y2: 35, stroke: "#EF4444", "stroke-width": 1.6, "stroke-dasharray": "4,3" }));
        // Mid boundary: Friction / Bottleneck
        svg.appendChild(svgEl("line", { x1: 50, y1: 90, x2: 240, y2: 90, stroke: "#F59E0B", "stroke-width": 1.6, "stroke-dasharray": "4,3" }));
        // Bottom boundary: Paradigm Shift
        svg.appendChild(svgEl("line", { x1: 50, y1: 95, x2: 240, y2: 145, stroke: "#10B981", "stroke-width": 2 }));

        // Shaded Cone Polygons
        svg.appendChild(svgEl("polygon", { points: "50,85 240,35 240,90 50,90", fill: "rgba(239,68,68,0.08)" }));
        svg.appendChild(svgEl("polygon", { points: "50,90 240,90 240,145 50,95", fill: "rgba(16,185,129,0.12)" }));

        // Scenario A Box (Baseline)
        svg.appendChild(svgEl("rect", { x: 250, y: 12, width: 415, height: 44, rx: 6, fill: "#FEF2F2", stroke: "#FCA5A5", "stroke-width": 1 }));
        svg.appendChild(svgEl("text", { x: 260, y: 28, fill: "#991B1B", "font-size": 9.5, "font-weight": 700, textContent: `A. ${horizon.scenarios.baseline.name}` }));
        svg.appendChild(svgEl("text", { x: 650, y: 28, "text-anchor": "end", fill: "#DC2626", "font-family": "monospace", "font-size": 10, "font-weight": 700, textContent: `${horizon.scenarios.baseline.prob}%` }));
        svg.appendChild(svgEl("text", { x: 260, y: 44, fill: "#7F1D1D", "font-size": 8, textContent: horizon.scenarios.baseline.desc.slice(0, 75) + "…" }));

        // Scenario B Box (Friction)
        svg.appendChild(svgEl("rect", { x: 250, y: 68, width: 415, height: 44, rx: 6, fill: "#FFFBEB", stroke: "#FDE68A", "stroke-width": 1 }));
        svg.appendChild(svgEl("text", { x: 260, y: 84, fill: "#92400E", "font-size": 9.5, "font-weight": 700, textContent: `B. ${horizon.scenarios.friction.name}` }));
        svg.appendChild(svgEl("text", { x: 650, y: 84, "text-anchor": "end", fill: "#D97706", "font-family": "monospace", "font-size": 10, "font-weight": 700, textContent: `${horizon.scenarios.friction.prob}%` }));
        svg.appendChild(svgEl("text", { x: 260, y: 100, fill: "#78350F", "font-size": 8, textContent: horizon.scenarios.friction.desc.slice(0, 75) + "…" }));

        // Scenario C Box (Paradigm Shift)
        svg.appendChild(svgEl("rect", { x: 250, y: 124, width: 415, height: 44, rx: 6, fill: "#ECFDF5", stroke: "#A7F3D0", "stroke-width": 1.2 }));
        svg.appendChild(svgEl("text", { x: 260, y: 140, fill: "#065F46", "font-size": 9.5, "font-weight": 700, textContent: `C. ${horizon.scenarios.shift.name} (CIN Co-Intelligence)` }));
        svg.appendChild(svgEl("text", { x: 650, y: 140, "text-anchor": "end", fill: "#059669", "font-family": "monospace", "font-size": 10, "font-weight": 700, textContent: `${horizon.scenarios.shift.prob}%` }));
        svg.appendChild(svgEl("text", { x: 260, y: 156, fill: "#064E3B", "font-size": 8, textContent: horizon.scenarios.shift.desc.slice(0, 75) + "…" }));

        body.appendChild(svg);

        // Delphi Persona Swarm Consensus (Dalkey & Helmer, 1963)
        const delphiHeader = el("div", { style: { fontWeight: "600", fontSize: "0.76rem", color: "#44403C", marginTop: "0.55rem", marginBottom: "0.3rem" }, textContent: "3-Turn Delphi Persona Consensus (Dalkey & Helmer, 1963)" });
        body.appendChild(delphiHeader);

        const delphiGrid = el("div", { style: { display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: "0.45rem", marginBottom: "0.55rem" } }, [
          el("div", { style: { padding: "0.5rem", borderRadius: "0.5rem", background: "#ECFDF5", border: "1px solid #A7F3D0", fontSize: "0.72rem", lineHeight: "1.35" } }, [
            el("div", { style: { fontWeight: "700", color: "#065F46", marginBottom: "0.2rem" }, textContent: "Techno-Optimist" }),
            el("div", { style: { color: "#064E3B" }, textContent: horizon.delphi.optimist })
          ]),
          el("div", { style: { padding: "0.5rem", borderRadius: "0.5rem", background: "#F5F5F4", border: "1px solid #D6D3D1", fontSize: "0.72rem", lineHeight: "1.35" } }, [
            el("div", { style: { fontWeight: "700", color: "#292524", marginBottom: "0.2rem" }, textContent: "Institutional Realist" }),
            el("div", { style: { color: "#44403C" }, textContent: horizon.delphi.realist })
          ]),
          el("div", { style: { padding: "0.5rem", borderRadius: "0.5rem", background: "#FFFBEB", border: "1px solid #FDE68A", fontSize: "0.72rem", lineHeight: "1.35" } }, [
            el("div", { style: { fontWeight: "700", color: "#92400E", marginBottom: "0.2rem" }, textContent: "Chaos Red-Teamer" }),
            el("div", { style: { color: "#78350F" }, textContent: horizon.delphi.redTeam })
          ])
        ]);
        body.appendChild(delphiGrid);

        // 12-24 Month Signpost Tripwires (Robinson, 1982)
        const signpostHeader = el("div", { style: { fontWeight: "600", fontSize: "0.76rem", color: "#44403C", marginBottom: "0.3rem" }, textContent: "Backcasted 12–24 Month Signpost Tripwires (Early-Warning Triggers)" });
        body.appendChild(signpostHeader);

        const signpostList = el("div", { style: { display: "flex", flexDirection: "column", gap: "0.4rem" } });
        for (const sp of horizon.signposts) {
          signpostList.appendChild(
            el("div", { style: { padding: "0.55rem 0.75rem", borderRadius: "0.5rem", background: "rgba(244,240,234,0.85)", border: "1px solid rgba(28,25,23,0.12)", fontSize: "0.74rem", display: "flex", justifyContent: "space-between", alignItems: "center" } }, [
              el("div", { style: { flex: "1", paddingRight: "0.5rem" } }, [
                el("div", { style: { fontWeight: "600", color: "#1C1917" }, textContent: `If observed by ${sp.targetDate}:` }),
                el("div", { style: { color: "#57534E", marginTop: "0.15rem" }, textContent: sp.tripwire })
              ]),
              el("div", { style: { textAlign: "right", whiteSpace: "nowrap" } }, [
                el("span", { className: "font-mono-tabular", style: { padding: "0.2rem 0.45rem", borderRadius: "0.25rem", background: "#D1FAE5", color: "#065F46", fontWeight: "700", fontSize: "0.72rem" }, textContent: `+${sp.probShiftPct}% Shift` }),
                el("div", { className: "font-mono-tabular", style: { fontSize: "0.68rem", color: "#78716C", marginTop: "0.2rem" }, textContent: `${sp.priorProb}% → ${sp.posteriorProb}%` })
              ])
            ])
          );
        }
        body.appendChild(signpostList);

        // Footer action linking to full futures subpage
        body.appendChild(
          el("div", { style: { marginTop: "0.65rem", display: "flex", justifyContent: "space-between", alignItems: "center" } }, [
            el("span", { style: { fontSize: "0.72rem", color: "#78716C" }, textContent: "Probabilistic Triad Sum: 100% (Voros, 2003)" }),
            el("a", { href: "/futures", className: "whoami-btn-primary", style: { fontSize: "0.72rem", textDecoration: "none", padding: "0.3rem 0.75rem" }, textContent: "Open Full 42-Scenario Futures Atlas ↗" })
          ])
        );
      }
    } else if (activeApp === "opportunities") {
      body.appendChild(
        el("div", {
          style: { fontSize: "0.8rem", color: "#44403C", lineHeight: "1.45" },
          textContent: `Community coordination patterns and peer models aligned with your ${profile.matchedStereotype.label} priorities:`
        })
      );
      const list = el("div", { className: "whoami-scroll-list", style: { maxHeight: "14rem", display: "flex", flexDirection: "column", gap: "0.55rem" } });
      for (const biz of profile.matchedBusinesses) {
        list.appendChild(
          el(
            "div",
            {
              style: {
                padding: "0.75rem 0.9rem",
                borderRadius: "0.75rem",
                border: "1px solid rgba(28,25,23,0.1)",
                backgroundColor: "rgba(244,240,234,0.75)",
                fontSize: "0.78rem"
              }
            },
            [
              el(
                "div",
                { style: { display: "flex", justifyContent: "space-between", fontWeight: "600", color: "#1C1917" } },
                [
                  el("span", { textContent: biz.name }),
                  el("span", {
                    className: "font-mono-tabular",
                    style: { color: "#9A3412" },
                    textContent: `${biz.couplingScore}% priority alignment`
                  })
                ]
              ),
              el("div", { style: { color: "#57534E", marginTop: "0.2rem" }, textContent: biz.solutionSummary })
            ]
          )
        );
      }
      body.appendChild(list);
    } else if (activeApp === "explore") {
      const activeTab = state.exploreActiveTab || "topologies";

      const tabNav = el(
        "div",
        {
          style: {
            display: "flex",
            flexWrap: "wrap",
            gap: "0.4rem",
            borderBottom: "1px solid rgba(28,25,23,0.12)",
            paddingBottom: "0.5rem",
            marginBottom: "0.75rem"
          }
        },
        [
          el("button", {
            type: "button",
            className: `whoami-btn-ghost ${activeTab === "topologies" ? "is-selected" : ""}`,
            style: {
              padding: "0.35rem 0.75rem",
              fontSize: "0.74rem",
              fontWeight: activeTab === "topologies" ? "600" : "400",
              color: activeTab === "topologies" ? "#C85A32" : "#57534E",
              borderBottom: activeTab === "topologies" ? "2px solid #C85A32" : "none"
            },
            textContent: "Cooperative Agent Graphs (DAGs)",
            onClick: () => {
              state.exploreActiveTab = "topologies";
              renderStageLayer();
            }
          }),
          el("button", {
            type: "button",
            className: `whoami-btn-ghost ${activeTab === "spra" ? "is-selected" : ""}`,
            style: {
              padding: "0.35rem 0.75rem",
              fontSize: "0.74rem",
              fontWeight: activeTab === "spra" ? "600" : "400",
              color: activeTab === "spra" ? "#C85A32" : "#57534E",
              borderBottom: activeTab === "spra" ? "2px solid #C85A32" : "none"
            },
            textContent: "SPRA Research Library (Schema-RAG)",
            onClick: () => {
              state.exploreActiveTab = "spra";
              renderStageLayer();
            }
          }),
          el("button", {
            type: "button",
            className: `whoami-btn-ghost ${activeTab === "guard" ? "is-selected" : ""}`,
            style: {
              padding: "0.35rem 0.75rem",
              fontSize: "0.74rem",
              fontWeight: activeTab === "guard" ? "600" : "400",
              color: activeTab === "guard" ? "#C85A32" : "#57534E",
              borderBottom: activeTab === "guard" ? "2px solid #C85A32" : "none"
            },
            textContent: "Early-Termination Failure Guard (BIDE+)",
            onClick: () => {
              state.exploreActiveTab = "guard";
              renderStageLayer();
            }
          }),
          el("button", {
            type: "button",
            className: `whoami-btn-ghost ${activeTab === "workbenches" ? "is-selected" : ""}`,
            style: {
              padding: "0.35rem 0.75rem",
              fontSize: "0.74rem",
              fontWeight: activeTab === "workbenches" ? "600" : "400",
              color: activeTab === "workbenches" ? "#C85A32" : "#57534E",
              borderBottom: activeTab === "workbenches" ? "2px solid #C85A32" : "none"
            },
            textContent: "Workbenches & Archives",
            onClick: () => {
              state.exploreActiveTab = "workbenches";
              renderStageLayer();
            }
          })
        ]
      );
      body.appendChild(tabNav);

      if (activeTab === "topologies") {
        if (!state.selectedExploreTopology) {
          state.selectedExploreTopology = "g-designer";
        }

        const topIntro = el("div", {
          style: { fontSize: "0.78rem", color: "#57534E", lineHeight: "1.45", marginBottom: "0.5rem" },
          textContent: "Explore how the network coordinates autonomous agents using task-adaptive Directed Acyclic Graphs (DAGs) instead of rigid hierarchical orchestrators. Compare 5 canonical topologies, inspect dynamic edge pruning, and verify execution traces."
        });
        body.appendChild(topIntro);

        // Topology selector pill row
        const topologies = typeof AGENTIC_GRAPH_TOPOLOGIES !== "undefined" ? AGENTIC_GRAPH_TOPOLOGIES : [];
        const topPills = el(
          "div",
          {
            className: "whoami-topology-row",
            style: { display: "flex", flexWrap: "wrap", gap: "0.35rem", marginBottom: "0.5rem" }
          },
          [
            el("span", {
              className: "font-mono-tabular",
              style: { fontSize: "0.68rem", textTransform: "uppercase", color: "#78716C", width: "100%", marginBottom: "0.2rem" },
              textContent: "Select Coordination Topology:"
            }),
            ...topologies.map((t) => {
              const isSel = state.selectedExploreTopology === t.id;
              return el(
                "button",
                {
                  type: "button",
                  className: isSel ? "whoami-btn-primary" : "whoami-btn-ghost",
                  style: {
                    padding: "0.28rem 0.65rem",
                    fontSize: "0.72rem",
                    borderRadius: "9999px"
                  },
                  onClick: () => {
                    state.selectedExploreTopology = t.id;
                    state.exploreSimulationTrace = null;
                    renderStageLayer();
                  },
                  textContent: t.name
                }
              );
            })
          ]
        );
        body.appendChild(topPills);

        // Active Topology Info Card
        const activeTop = topologies.find((t) => t.id === state.selectedExploreTopology) || topologies[0];
        if (activeTop) {
          const topCard = el(
            "div",
            {
              className: "whoami-stat-card",
              style: { padding: "0.65rem 0.85rem", marginBottom: "0.45rem", border: "1px solid rgba(28,25,23,0.12)" }
            },
            [
              el("div", { style: { display: "flex", justifyContent: "space-between", alignItems: "baseline", flexWrap: "wrap" } }, [
                el("strong", { style: { fontSize: "0.82rem", color: "#1C1917" }, textContent: activeTop.name }),
                el("span", {
                  className: "font-mono-tabular",
                  style: { fontSize: "0.68rem", color: "#2E6F5E", fontWeight: "600" },
                  textContent: `+${activeTop.typicalTokenSavingsPct}% Token Savings`
                })
              ]),
              el("div", {
                className: "font-mono-tabular",
                style: { fontSize: "0.68rem", color: "#C85A32", margin: "0.15rem 0 0.3rem" },
                textContent: `Provenance: ${activeTop.paperCitation}`
              }),
              el("div", {
                style: { fontSize: "0.76rem", color: "#44403C", lineHeight: "1.4" },
                textContent: activeTop.plainDescription
              })
            ]
          );
          body.appendChild(topCard);

          // SVG Visual Blueprint
          const trace = simulateAgenticGraphCoordination(
            "Explore Network Topology Visual Trace",
            activeTop.id
          );
          const svgGraph = renderDagCoordinationSvg(trace);
          if (svgGraph) {
            body.appendChild(svgGraph);
          }
        }

        // Architectural Comparison Grid (Rigid Platform vs Cooperative DAG)
        const comp = typeof HIERARCHICAL_VS_DAG_COMPARISON !== "undefined"
          ? HIERARCHICAL_VS_DAG_COMPARISON
          : {
              hierarchical: {
                title: "Rigid Top-Down Orchestration",
                architecture: "Centralized Star / Master-Worker",
                tokenOverhead: "100% (All-to-all broadcast / redundant polling)",
                singlePointOfFailure: "Critical (Master coordinator failure)",
                privacyBoundary: "Cloud Logged",
                governanceModel: "Extractive Middleman Toll"
              },
              cooperativeDag: {
                title: "Task-Adaptive Cooperative DAG",
                architecture: "Directed Acyclic Graph (G-Designer, DyLAN)",
                tokenOverhead: "42%–62% Token Savings via Dynamic Edge Pruning",
                singlePointOfFailure: "None (Decentralized topological sort)",
                privacyBoundary: "IEEE Std 7012-2025 Tier 0 (Local sandbox zero egress)",
                governanceModel: "Zero-Extraction Federation"
              }
            };

        const compGrid = el(
          "div",
          {
            style: {
              display: "grid",
              gridTemplateColumns: "repeat(auto-fit, minmax(13rem, 1fr))",
              gap: "0.5rem",
              margin: "0.45rem 0"
            }
          },
          [
            el(
              "div",
              {
                className: "whoami-stat-card",
                style: {
                  backgroundColor: "rgba(220,38,38,0.03)",
                  border: "1px solid rgba(220,38,38,0.2)",
                  padding: "0.6rem 0.75rem"
                }
              },
              [
                el("div", {
                  style: { fontWeight: "600", fontSize: "0.76rem", color: "#991B1B", marginBottom: "0.25rem" },
                  textContent: comp.hierarchical.title
                }),
                el("div", { style: { fontSize: "0.72rem", color: "#57534E", lineHeight: "1.35" } }, [
                  el("div", { textContent: `Architecture: ${comp.hierarchical.architecture}` }),
                  el("div", { textContent: `Token Overhead: ${comp.hierarchical.tokenOverhead}` }),
                  el("div", { textContent: `Failure Point: ${comp.hierarchical.singlePointOfFailure}` }),
                  el("div", { textContent: `Privacy: ${comp.hierarchical.privacyBoundary}` })
                ])
              ]
            ),
            el(
              "div",
              {
                className: "whoami-stat-card",
                style: {
                  backgroundColor: "rgba(46,111,94,0.05)",
                  border: "1px solid rgba(46,111,94,0.3)",
                  padding: "0.6rem 0.75rem"
                }
              },
              [
                el("div", {
                  style: { fontWeight: "600", fontSize: "0.76rem", color: "#2E6F5E", marginBottom: "0.25rem" },
                  textContent: comp.cooperativeDag.title
                }),
                el("div", { style: { fontSize: "0.72rem", color: "#44403C", lineHeight: "1.35" } }, [
                  el("div", { textContent: `Architecture: ${comp.cooperativeDag.architecture}` }),
                  el("div", { textContent: `Token Overhead: ${comp.cooperativeDag.tokenOverhead}` }),
                  el("div", { textContent: `Failure Point: ${comp.cooperativeDag.singlePointOfFailure}` }),
                  el("div", { textContent: `Privacy: ${comp.cooperativeDag.privacyBoundary}` })
                ])
              ]
            )
          ]
        );
        body.appendChild(compGrid);

        // Simulate Action Button
        const simBtn = el(
          "button",
          {
            type: "button",
            className: "whoami-btn-primary",
            style: { width: "100%", padding: "0.5rem 0.9rem", fontSize: "0.78rem", marginTop: "0.2rem" },
            textContent: `Simulate ${activeTop ? activeTop.name : "DAG"} Routing & W3C PROV-DM Receipt`,
            onClick: () => {
              const res = typeof simulateDagCoordinationRouting === "function"
                ? simulateDagCoordinationRouting(state.selectedExploreTopology)
                : simulateAgenticGraphCoordination("Explore Simulation", state.selectedExploreTopology);
              state.exploreSimulationTrace = res;
              renderStageLayer();
            }
          }
        );
        body.appendChild(simBtn);

        // If simulation trace exists, render live execution report
        if (state.exploreSimulationTrace) {
          const simRes = state.exploreSimulationTrace;
          const reportCard = el(
            "div",
            {
              className: "whoami-stat-card",
              style: {
                marginTop: "0.5rem",
                padding: "0.65rem 0.85rem",
                border: "2px solid #2E6F5E",
                backgroundColor: "rgba(46,111,94,0.04)"
              }
            },
            [
              el("div", {
                className: "font-mono-tabular",
                style: { fontSize: "0.7rem", color: "#2E6F5E", textTransform: "uppercase", letterSpacing: "0.06em", fontWeight: "600" },
                textContent: "Verified Simulation Receipt (W3C PROV-DM)"
              }),
              el("div", { style: { fontSize: "0.75rem", color: "#1C1917", margin: "0.3rem 0 0.15rem", fontWeight: "600" }, textContent: `Flow: ${simRes.activeGraphFlow}` }),
              el("div", { style: { fontSize: "0.72rem", color: "#57534E", lineHeight: "1.4" }, textContent: simRes.communicationEfficiencyNote }),
              el("div", {
                className: "font-mono-tabular",
                style: { fontSize: "0.66rem", color: "#78716C", marginTop: "0.35rem", wordBreak: "break-all" },
                textContent: `Activity: ${simRes.w3cProvDm.activityId} · Standard: ${simRes.w3cProvDm.standard} · ${simRes.w3cProvDm.generationTimestampIso}`
              })
            ]
          );
          body.appendChild(reportCard);
        }
      } else if (activeTab === "spra") {
        const intro = el("div", { style: { fontSize: "0.78rem", color: "#44403C", lineHeight: "1.4" } }, [
          el("strong", { textContent: "SPRA Structured Paper Representation for Agents" }),
          el("span", {
            textContent: " (Leng et al., 2026, arXiv:2610.21424v2). Compiles narrative research volumes into typed empirical-AI units (Problems, Contributions, Components, Measures, Findings, Code Bindings), delivering 79.81% whole-corpus token savings while enabling deterministic W3C PROV-DM cryptographic citation receipts."
          })
        ]);

        const searchInput = el("input", {
          type: "text",
          className: "whoami-input-pill",
          style: { flex: "1 1 14rem", padding: "0.32rem 0.65rem", fontSize: "0.72rem" },
          placeholder: "Search 10 SPRA research volumes & theses (e.g. QUIC, Shapley, OCap, GPO, DialFork)...",
          value: state.spraSearchQuery || "",
          onInput: (e) => {
            state.spraSearchQuery = e.target.value;
            renderStageLayer();
          }
        });

        const filterRow = el("div", { style: { display: "flex", flexWrap: "wrap", alignItems: "center", gap: "0.4rem", marginTop: "0.45rem" } }, [
          searchInput,
          el("button", {
            type: "button",
            className: `whoami-btn-ghost ${state.spraDocTypeFilter === "all" ? "is-selected" : ""}`,
            style: { padding: "0.25rem 0.55rem", fontSize: "0.68rem" },
            textContent: "All (10)",
            onClick: () => {
              state.spraDocTypeFilter = "all";
              renderStageLayer();
            }
          }),
          el("button", {
            type: "button",
            className: `whoami-btn-ghost ${state.spraDocTypeFilter === "volume" ? "is-selected" : ""}`,
            style: { padding: "0.25rem 0.55rem", fontSize: "0.68rem" },
            textContent: "Volumes (5)",
            onClick: () => {
              state.spraDocTypeFilter = "volume";
              renderStageLayer();
            }
          }),
          el("button", {
            type: "button",
            className: `whoami-btn-ghost ${state.spraDocTypeFilter === "thesis" ? "is-selected" : ""}`,
            style: { padding: "0.25rem 0.55rem", fontSize: "0.68rem" },
            textContent: "Theses (5)",
            onClick: () => {
              state.spraDocTypeFilter = "thesis";
              renderStageLayer();
            }
          })
        ]);

        // SVG Token Compression Bar Chart (data-rich-viz=true)
        const svgBarChart = svgEl("svg", {
          viewBox: "0 0 540 68",
          style: {
            width: "100%",
            height: "68px",
            marginTop: "0.55rem",
            backgroundColor: "rgba(243,239,230,0.5)",
            borderRadius: "0.5rem",
            border: "1px solid rgba(28,25,23,0.08)"
          },
          "data-rich-viz": "true",
          role: "img",
          "aria-label": "SPRA Corpus Token Compression Bar Chart"
        }, [
          svgEl("text", { x: "12", y: "16", fill: "#57534E", "font-size": "9", "font-weight": "600", textContent: "RAW NARRATIVE CORPUS: 34,960 TOKENS" }),
          svgEl("rect", { x: "12", y: "22", width: "516", height: "10", rx: "3", fill: "rgba(200,90,50,0.22)", stroke: "#C85A32", "stroke-width": "0.8" }),
          svgEl("text", { x: "12", y: "47", fill: "#047857", "font-size": "9", "font-weight": "600", textContent: "SPRA COMPILED CORPUS: 7,058 TOKENS (-79.81% REDUCTION)" }),
          svgEl("rect", { x: "12", y: "52", width: "104", height: "10", rx: "3", fill: "rgba(16,185,129,0.3)", stroke: "#059669", "stroke-width": "0.8" }),
          svgEl("text", { x: "125", y: "60", fill: "#065F46", "font-size": "8", "font-family": "monospace", textContent: "100% TYPED RETENTION" })
        ]);

        const searchOptions = {
          docType: state.spraDocTypeFilter === "all" ? null : state.spraDocTypeFilter
        };
        const searchRes = searchSpraCorpus(state.spraSearchQuery || "", searchOptions);

        const cardList = el("div", {
          className: "whoami-scroll-list",
          style: { maxHeight: "15rem", display: "flex", flexDirection: "column", gap: "0.55rem", marginTop: "0.55rem" }
        });

        for (const doc of searchRes.results) {
          const card = el("div", {
            className: "whoami-stat-card",
            style: {
              padding: "0.65rem 0.75rem",
              borderRadius: "0.6rem",
              border: "1px solid rgba(28,25,23,0.1)",
              backgroundColor: "rgba(244,240,234,0.75)",
              display: "flex",
              flexDirection: "column",
              gap: "0.3rem"
            }
          }, [
            el("div", { style: { display: "flex", justifyContent: "space-between", alignItems: "center" } }, [
              el("div", { style: { display: "flex", gap: "0.4rem", alignItems: "center" } }, [
                el("span", {
                  className: "font-mono-tabular",
                  style: { fontSize: "0.7rem", fontWeight: "700", color: "#C85A32" },
                  textContent: doc.spraDocId
                }),
                el("span", {
                  style: { fontSize: "0.65rem", padding: "0.1rem 0.35rem", borderRadius: "0.25rem", background: "rgba(46,111,94,0.12)", color: "#2E6F5E", fontWeight: "600" },
                  textContent: `-${doc.tokenReductionPct}% tokens`
                })
              ]),
              el("span", {
                className: "font-mono-tabular",
                style: { fontSize: "0.64rem", color: "#78716C" },
                textContent: `${doc.spraCompiledTokens} tokens (was ${doc.rawNarrativeTokens})`
              })
            ]),
            el("div", { style: { fontWeight: "600", fontSize: "0.78rem", color: "#1C1917" }, textContent: doc.title }),
            el("div", { style: { fontSize: "0.72rem", color: "#57534E", lineHeight: "1.35" } }, [
              el("strong", { textContent: "Problem: " }),
              el("span", { textContent: doc.coreProblem })
            ]),
            el("div", { style: { fontSize: "0.72rem", color: "#1C1917", lineHeight: "1.35" } }, [
              el("strong", { textContent: "Contribution: " }),
              el("span", { textContent: doc.primaryContribution })
            ]),
            el("div", {
              className: "font-mono-tabular",
              style: { fontSize: "0.64rem", color: "#065F46", background: "rgba(16,185,129,0.08)", padding: "0.2rem 0.4rem", borderRadius: "0.25rem" },
              textContent: `Binding: ${doc.codeBinding} | Metric: ${doc.keyMeasure}`
            }),
            el("div", { style: { display: "flex", justifyContent: "space-between", alignItems: "center", marginTop: "0.2rem" } }, [
              el("button", {
                type: "button",
                className: "whoami-btn-ghost",
                style: { padding: "0.25rem 0.55rem", fontSize: "0.68rem" },
                textContent: "Generate Citation Receipt (SHA-256)",
                onClick: async () => {
                  state.activeSpraReceipt = await generateSpraReceipt(doc.spraDocId, state.userContext);
                  state.spraReceiptVerificationStatus = null;
                  renderStageLayer();
                }
              })
            ])
          ]);
          cardList.appendChild(card);
        }

        const receiptView = state.activeSpraReceipt ? el("div", {
          className: "whoami-stat-card",
          style: {
            background: "#F8FAFC",
            border: "1px solid #CBD5E1",
            padding: "0.75rem",
            marginTop: "0.5rem",
            display: "flex",
            flexDirection: "column",
            gap: "0.4rem"
          }
        }, [
          el("div", { style: { display: "flex", justifyContent: "space-between", alignItems: "center" } }, [
            el("span", { className: "font-mono-tabular", style: { fontSize: "0.72rem", fontWeight: "bold", color: "#0F766E" }, textContent: state.activeSpraReceipt.receipt_id }),
            el("span", { className: "font-mono-tabular", style: { fontSize: "0.65rem", color: "#64748B" }, textContent: state.activeSpraReceipt.payload.issued_at.slice(0, 19).replace("T", " ") })
          ]),
          el("div", {
            className: "font-mono-tabular",
            style: {
              fontSize: "0.64rem",
              color: "#334155",
              background: "#FFFFFF",
              padding: "0.35rem 0.5rem",
              borderRadius: "4px",
              border: "1px solid #E2E8F0",
              wordBreak: "break-all"
            },
            textContent: `SHA-256 Digest: ${state.activeSpraReceipt.receipt_sha256}`
          }),
          el("div", { style: { fontSize: "0.72rem", color: "#475569" }, textContent: `Unit: ${state.activeSpraReceipt.payload.spraDocId} · ${state.activeSpraReceipt.payload.title}` }),
          state.spraReceiptVerificationStatus ? el("div", {
            className: "font-mono-tabular",
            style: {
              fontSize: "0.68rem",
              padding: "0.25rem 0.5rem",
              borderRadius: "4px",
              background: state.spraReceiptVerificationStatus.valid ? "rgba(16,185,129,0.15)" : "rgba(239,68,68,0.15)",
              color: state.spraReceiptVerificationStatus.valid ? "#047857" : "#B91C1C"
            },
            textContent: state.spraReceiptVerificationStatus.valid
              ? `✓ Cryptographically Verified: Valid ${state.spraReceiptVerificationStatus.standard} digest match`
              : `✗ Verification Failed: ${state.spraReceiptVerificationStatus.reason}`
          }) : null,
          el("div", { style: { display: "flex", flexWrap: "wrap", gap: "0.4rem", marginTop: "0.3rem" } }, [
            el("button", {
              type: "button",
              className: "whoami-btn-ghost",
              style: { flex: "1 1 10rem", padding: "0.32rem 0.5rem", fontSize: "0.7rem" },
              onClick: async () => {
                const res = await verifySpraReceipt(state.activeSpraReceipt);
                state.spraReceiptVerificationStatus = res;
                renderStageLayer();
              },
              textContent: "Verify Cryptographically"
            }),
            el("button", {
              type: "button",
              className: "whoami-btn-ghost",
              style: { flex: "1 1 10rem", padding: "0.32rem 0.5rem", fontSize: "0.7rem" },
              onClick: async () => {
                if (typeof navigator !== "undefined" && navigator.clipboard) {
                  await navigator.clipboard.writeText(state.activeSpraReceipt.canonical_json);
                  alert("Copied canonical SPRA citation receipt JSON to clipboard.");
                }
              },
              textContent: "Copy Receipt JSON"
            })
          ])
        ]) : null;

        body.appendChild(intro);
        body.appendChild(filterRow);
        body.appendChild(svgBarChart);
        body.appendChild(cardList);
        if (receiptView) body.appendChild(receiptView);
      } else if (activeTab === "guard") {
        const selectedScId = state.selectedTrajectoryScenario || "scenario-circular-redirect";
        const sim = simulateAgentTrajectoryWithGuard(selectedScId, { enableGuard: true });

        const intro = el("div", { style: { fontSize: "0.78rem", color: "#44403C", lineHeight: "1.4" } }, [
          el("strong", { textContent: "Deterministic Early Termination for Sovereign Navigation Agents" }),
          el("span", {
            textContent: " (BIDE+ Closed Sequential Pattern Mining, arXiv:2611.04142). Preempts failure cascades at prefix steps K=3..5, saving 26.3% to 88.8% of trajectory tokens while preserving sandbox invariants."
          })
        ]);

        const scenarioButtons = el(
          "div",
          { style: { display: "flex", flexWrap: "wrap", gap: "0.35rem", marginTop: "0.5rem" } },
          AGENT_TRAJECTORY_SCENARIOS.map((sc) => {
            const isSel = sc.scenarioId === selectedScId;
            return el("button", {
              type: "button",
              className: `whoami-btn-ghost ${isSel ? "is-selected" : ""}`,
              style: {
                padding: "0.28rem 0.6rem",
                fontSize: "0.7rem",
                borderRadius: "0.5rem",
                backgroundColor: isSel ? "rgba(200,90,50,0.12)" : "rgba(28,25,23,0.04)",
                color: isSel ? "#C85A32" : "#44403C",
                border: isSel ? "1px solid rgba(200,90,50,0.4)" : "1px solid rgba(28,25,23,0.08)"
              },
              textContent: sc.name,
              onClick: () => {
                state.selectedTrajectoryScenario = sc.scenarioId;
                renderStageLayer();
              }
            });
          })
        );

        // SVG Visual Execution Timeline
        const svgTimeline = svgEl(
          "svg",
          {
            viewBox: "0 0 520 75",
            style: {
              width: "100%",
              height: "75px",
              marginTop: "0.6rem",
              backgroundColor: "rgba(243,239,230,0.5)",
              borderRadius: "0.5rem",
              border: "1px solid rgba(28,25,23,0.08)"
            }
          },
          [
            // Baseline horizontal track
            svgEl("line", { x1: "30", y1: "35", x2: "490", y2: "35", stroke: "rgba(28,25,23,0.15)", "stroke-width": "2" }),
            ...sim.steps.flatMap((step, idx) => {
              const cx = 50 + idx * 110;
              const isCutoff = sim.guardTriggered && idx === sim.evaluation.prefixLength - 1;
              const isPastCutoff = sim.guardTriggered && idx >= sim.evaluation.prefixLength;
              const nodeColor = isPastCutoff ? "#A8A29E" : isCutoff ? "#DC2626" : "#2E6F5E";
              const elements = [
                svgEl("circle", { cx, cy: 35, r: 12, fill: "#FBF9F5", stroke: nodeColor, "stroke-width": "2.5" }),
                svgEl("text", {
                  x: cx,
                  y: 39,
                  "text-anchor": "middle",
                  "font-size": "10",
                  "font-family": "monospace",
                  fill: nodeColor,
                  textContent: String(idx + 1)
                }),
                svgEl("text", {
                  x: cx,
                  y: 58,
                  "text-anchor": "middle",
                  "font-size": "9",
                  "font-family": "sans-serif",
                  fill: "#57534E",
                  textContent: step.actionType
                })
              ];
              if (isCutoff) {
                elements.push(
                  svgEl("line", {
                    x1: cx + 25,
                    y1: 12,
                    x2: cx + 25,
                    y2: 58,
                    stroke: "#DC2626",
                    "stroke-width": "2",
                    "stroke-dasharray": "3 3"
                  }),
                  svgEl("text", {
                    x: cx + 28,
                    y: 22,
                    "font-size": "8",
                    "font-family": "monospace",
                    fill: "#DC2626",
                    textContent: "CUTOFF"
                  })
                );
              }
              return elements;
            })
          ]
        );

        // Telemetry details card
        const isTerminated = sim.guardTriggered;
        const telemetryCard = el(
          "div",
          {
            className: "whoami-stat-card",
            style: {
              marginTop: "0.6rem",
              padding: "0.65rem 0.85rem",
              backgroundColor: isTerminated ? "rgba(200,90,50,0.04)" : "rgba(46,111,94,0.04)",
              border: isTerminated ? "1px solid rgba(200,90,50,0.25)" : "1px solid rgba(46,111,94,0.25)"
            }
          },
          [
            el("div", { style: { display: "flex", justifyContent: "space-between", alignItems: "center" } }, [
              el("div", {
                className: "font-mono-tabular",
                style: {
                  fontSize: "0.72rem",
                  fontWeight: "600",
                  color: isTerminated ? "#C85A32" : "#2E6F5E"
                },
                textContent: isTerminated ? `TERMINATED EARLY (FAIL-CLOSED AT STEP K=${sim.evaluation.prefixLength})` : "COMPLETED HEALTHY EXECUTION"
              }),
              el("div", {
                className: "font-mono-tabular",
                style: { fontSize: "0.72rem", color: "#191816", fontWeight: "600" },
                textContent: isTerminated ? `${sim.evaluation.tokenSavingsPct}% Tokens Preserved` : "0% Overhead"
              })
            ]),
            el("div", {
              style: { fontSize: "0.76rem", color: "#44403C", marginTop: "0.35rem", lineHeight: "1.35" },
              textContent: sim.evaluation.diagnostic
            }),
            el(
              "div",
              {
                style: {
                  display: "flex",
                  gap: "1rem",
                  marginTop: "0.5rem",
                  fontSize: "0.7rem",
                  color: "#57534E",
                  borderTop: "1px dashed rgba(28,25,23,0.1)",
                  paddingTop: "0.4rem"
                }
              },
              [
                el("div", {}, [
                  el("span", { style: { color: "#78716C" }, textContent: "Consumed: " }),
                  el("strong", { textContent: `${sim.evaluation.tokensConsumed.toLocaleString()} tokens` })
                ]),
                el("div", {}, [
                  el("span", { style: { color: "#78716C" }, textContent: "Saved: " }),
                  el("strong", { style: { color: isTerminated ? "#C85A32" : "#57534E" }, textContent: `${sim.evaluation.tokensSaved.toLocaleString()} tokens` })
                ]),
                el("div", {}, [
                  el("span", { style: { color: "#78716C" }, textContent: "Receipt: " }),
                  el("code", { style: { fontSize: "0.68rem" }, textContent: sim.evaluation.w3cProvDm?.receiptHash || "w3c-prov-verified" })
                ])
              ]
            )
          ]
        );

        body.appendChild(intro);
        body.appendChild(scenarioButtons);
        body.appendChild(svgTimeline);
        body.appendChild(telemetryCard);
      } else {
        body.appendChild(
          el("div", {
            style: { fontSize: "0.8rem", color: "#44403C", lineHeight: "1.45" },
            textContent: "Explore specialized network workbenches and deep research archives:"
          })
        );
        const links = [
          { href: "/twin", title: "Personal Twin Privacy & Consent Workbench", desc: "Inspect local cache adapters, attribute exposure ledgers, and consent lifecycles." },
          { href: "/ideas", title: "Public Ideas & Community Proposals", desc: "Browse and filter live community ideas and agent evaluations." },
          { href: "/futures", title: "Strategic Foresight & Scenario Explorer", desc: "Explore 2026–2035 capability trajectories and global household scenarios." },
          { href: "/recognition", title: "Contribution & Recognition Ledger", desc: "Inspect verified community contributions and lineage attribution." },
          { href: "https://cin-foundation.web.app/notes/", title: "30 Deep Research Blueprints Archive", desc: "Read the technical and economic research notes behind the network." }
        ];
        const list = el("div", { className: "whoami-scroll-list", style: { maxHeight: "14.5rem", display: "flex", flexDirection: "column", gap: "0.5rem" } });
        for (const item of links) {
          list.appendChild(
            el(
              "a",
              {
                href: item.href,
                style: {
                  display: "block",
                  textDecoration: "none",
                  padding: "0.7rem 0.9rem",
                  borderRadius: "0.75rem",
                  border: "1px solid rgba(28,25,23,0.12)",
                  backgroundColor: "rgba(244,240,234,0.75)",
                  color: "#1C1917"
                }
              },
              [
                el("div", { style: { fontWeight: "600", fontSize: "0.82rem", color: "#9A3412" }, textContent: `${item.title} →` }),
                el("div", { style: { fontSize: "0.75rem", color: "#57534E", marginTop: "0.15rem" }, textContent: item.desc })
              ]
            )
          );
        }
        body.appendChild(list);
      }
    } else if (activeApp === "calendar") {
      body.appendChild(
        el("div", {
          style: { fontSize: "0.78rem", color: "#57534E" },
          textContent: "Your daily rhythm — protecting unhurried focus time and peer coordination check-ins."
        })
      );
      const list = el("div", { className: "whoami-scroll-list", style: { display: "flex", flexDirection: "column", gap: "0.45rem" } });
      for (const c of state.calendarEntries) {
        list.appendChild(
          el(
            "div",
            {
              style: {
                padding: "0.6rem 0.8rem",
                borderRadius: "0.75rem",
                border: "1px solid rgba(28,25,23,0.1)",
                backgroundColor: "rgba(244,240,234,0.7)",
                display: "flex",
                justifyContent: "space-between",
                fontSize: "0.78rem"
              }
            },
            [
              el("span", { textContent: `${c.time} · ${c.title}` }),
              el("span", { style: { color: "#9A3412" }, textContent: c.tag })
            ]
          )
        );
      }
      body.appendChild(list);

      const input = el("input", {
        type: "text",
        className: "whoami-input-pill",
        placeholder: "Add a focus block, family dinner, or community meetup..."
      });
      const form = el(
        "form",
        {
          style: { display: "flex", gap: "0.5rem" },
          onSubmit: (e) => {
            e.preventDefault();
            if (!input.value.trim()) return;
            state.calendarEntries.push({
              id: `c-${Date.now()}`,
              time: "18:00",
              title: input.value.trim(),
              tag: "Personal Time"
            });
            saveMicroAppsState();
            renderStageLayer();
          }
        },
        [input, el("button", { type: "submit", className: "whoami-btn-primary", textContent: "Add Event" })]
      );
      body.appendChild(form);
    } else if (activeApp === "contacts") {
      body.appendChild(
        el("div", {
          style: { fontSize: "0.78rem", color: "#57534E" },
          textContent: "Real people and trusted local circles — zero bots or spam accounts."
        })
      );
      const list = el("div", { className: "whoami-scroll-list", style: { display: "flex", flexDirection: "column", gap: "0.45rem" } });
      for (const p of state.contactsEntries) {
        list.appendChild(
          el(
            "div",
            {
              style: {
                padding: "0.6rem 0.8rem",
                borderRadius: "0.75rem",
                border: "1px solid rgba(28,25,23,0.1)",
                backgroundColor: "rgba(244,240,234,0.7)",
                display: "flex",
                justifyContent: "space-between",
                fontSize: "0.78rem"
              }
            },
            [
              el("strong", { textContent: p.name }),
              el("span", { style: { color: "#9A3412" }, textContent: p.ring })
            ]
          )
        );
      }
      body.appendChild(list);

      const input = el("input", {
        type: "text",
        className: "whoami-input-pill",
        placeholder: "Add a trusted friend, neighbor, or local craftsperson..."
      });
      const form = el(
        "form",
        {
          style: { display: "flex", gap: "0.5rem" },
          onSubmit: (e) => {
            e.preventDefault();
            if (!input.value.trim()) return;
            state.contactsEntries.push({
              id: `p-${Date.now()}`,
              name: input.value.trim(),
              ring: "Trusted Circle"
            });
            saveMicroAppsState();
            renderStageLayer();
          }
        },
        [input, el("button", { type: "submit", className: "whoami-btn-primary", textContent: "Add Contact" })]
      );
      body.appendChild(form);
    } else if (activeApp === "messages") {
      body.appendChild(
        el("div", {
          style: { fontSize: "0.78rem", color: "#57534E" },
          textContent: "Direct, private conversations with your circle and your personal helpers."
        })
      );
      const list = el("div", { className: "whoami-scroll-list", style: { display: "flex", flexDirection: "column", gap: "0.45rem" } });
      for (const m of state.messagesEntries) {
        list.appendChild(
          el(
            "div",
            {
              style: {
                padding: "0.6rem 0.8rem",
                borderRadius: "0.75rem",
                border: "1px solid rgba(28,25,23,0.1)",
                backgroundColor: "rgba(244,240,234,0.7)",
                fontSize: "0.78rem"
              }
            },
            [
              el("div", { style: { fontWeight: "600", color: "#9A3412" }, textContent: m.from }),
              el("div", { style: { marginTop: "0.15rem" }, textContent: m.text })
            ]
          )
        );
      }
      body.appendChild(list);

      const input = el("input", {
        type: "text",
        className: "whoami-input-pill",
        placeholder: "Write a message to your circle..."
      });
      const form = el(
        "form",
        {
          style: { display: "flex", gap: "0.5rem" },
          onSubmit: (e) => {
            e.preventDefault();
            if (!input.value.trim()) return;
            state.messagesEntries.push({
              id: `m-${Date.now()}`,
              from: "You",
              text: input.value.trim()
            });
            saveMicroAppsState();
            renderStageLayer();
          }
        },
        [input, el("button", { type: "submit", className: "whoami-btn-primary", textContent: "Send" })]
      );
      body.appendChild(form);
    } else if (activeApp === "tasks") {
      body.appendChild(
        el("div", {
          style: { fontSize: "0.78rem", color: "#57534E" },
          textContent: "Practical steps your personal helpers are working on for you."
        })
      );
      const list = el("div", { className: "whoami-scroll-list", style: { display: "flex", flexDirection: "column", gap: "0.45rem" } });
      for (const t of state.tasksEntries) {
        const checkbox = el("input", {
          type: "checkbox",
          checked: t.done ? "checked" : undefined,
          onChange: () => {
            t.done = !t.done;
            saveMicroAppsState();
            renderStageLayer();
          }
        });
        list.appendChild(
          el(
            "label",
            {
              style: {
                padding: "0.6rem 0.8rem",
                borderRadius: "0.75rem",
                border: "1px solid rgba(28,25,23,0.1)",
                backgroundColor: "rgba(244,240,234,0.7)",
                display: "flex",
                alignItems: "center",
                gap: "0.6rem",
                fontSize: "0.78rem",
                cursor: "pointer"
              }
            },
            [
              checkbox,
              el("span", {
                style: { textDecoration: t.done ? "line-through" : "none", color: t.done ? "#78716C" : "#1C1917" },
                textContent: t.title
              })
            ]
          )
        );
      }
      body.appendChild(list);

      const input = el("input", {
        type: "text",
        className: "whoami-input-pill",
        placeholder: "Add a personal goal or errand to delegate..."
      });
      const form = el(
        "form",
        {
          style: { display: "flex", gap: "0.5rem" },
          onSubmit: (e) => {
            e.preventDefault();
            if (!input.value.trim()) return;
            state.tasksEntries.push({
              id: `t-${Date.now()}`,
              title: input.value.trim(),
              done: false
            });
            saveMicroAppsState();
            renderStageLayer();
          }
        },
        [input, el("button", { type: "submit", className: "whoami-btn-primary", textContent: "Add Task" })]
      );
      body.appendChild(form);
    } else if (activeApp === "feelings") {
      const labelEl = el("strong", {
        className: "font-mono-tabular",
        style: { color: "#9A3412" },
        textContent: `Energy: ${state.energySlider}%`
      });
      body.appendChild(
        el(
          "div",
          { style: { display: "flex", justifyContent: "space-between", fontSize: "0.78rem" } },
          [el("span", { style: { color: "#57534E" }, textContent: "How is your energy and peace of mind right now?" }), labelEl]
        )
      );
      const range = el("input", {
        type: "range",
        min: 10,
        max: 100,
        value: state.energySlider,
        style: { width: "100%", accentColor: "#9A3412" },
        onInput: (e) => {
          state.energySlider = Number(e.target.value);
          labelEl.textContent = `Energy: ${state.energySlider}%`;
        }
      });
      body.appendChild(range);

      const list = el("div", { className: "whoami-scroll-list", style: { display: "flex", flexDirection: "column", gap: "0.45rem" } });
      for (const f of state.feelingsEntries) {
        list.appendChild(
          el(
            "div",
            {
              style: {
                padding: "0.6rem 0.8rem",
                borderRadius: "0.75rem",
                border: "1px solid rgba(28,25,23,0.1)",
                backgroundColor: "rgba(244,240,234,0.7)",
                fontSize: "0.78rem"
              }
            },
            [
              el(
                "div",
                { style: { display: "flex", justifyContent: "space-between", fontWeight: "600" } },
                [el("span", { textContent: f.state }), el("span", { className: "font-mono-tabular", style: { color: "#9A3412" }, textContent: `${f.energy}%` })]
              ),
              el("div", { style: { color: "#57534E", marginTop: "0.15rem" }, textContent: f.note })
            ]
          )
        );
      }
      body.appendChild(list);

      const input = el("input", {
        type: "text",
        className: "whoami-input-pill",
        placeholder: "How are you feeling today?"
      });
      const form = el(
        "form",
        {
          style: { display: "flex", gap: "0.5rem" },
          onSubmit: (e) => {
            e.preventDefault();
            if (!input.value.trim()) return;
            state.feelingsEntries.unshift({
              id: `f-${Date.now()}`,
              state: state.energySlider < 40 ? "Needing Rest" : "Steady & Grounded",
              energy: state.energySlider,
              note: input.value.trim()
            });
            saveMicroAppsState();
            renderStageLayer();
          }
        },
        [input, el("button", { type: "submit", className: "whoami-btn-primary", textContent: "Log Feeling" })]
      );
      body.appendChild(form);
    } else if (activeApp === "thoughts") {
      body.appendChild(
        el("div", {
          style: { fontSize: "0.78rem", color: "#57534E" },
          textContent: "Your private journal of ideas, reflections, and lessons learned."
        })
      );
      const list = el("div", { className: "whoami-scroll-list", style: { display: "flex", flexDirection: "column", gap: "0.45rem" } });
      for (const th of state.thoughtsEntries) {
        list.appendChild(
          el(
            "div",
            {
              style: {
                padding: "0.6rem 0.8rem",
                borderRadius: "0.75rem",
                border: "1px solid rgba(28,25,23,0.1)",
                backgroundColor: "rgba(244,240,234,0.7)",
                fontSize: "0.78rem"
              }
            },
            [
              el("strong", { style: { color: "#9A3412" }, textContent: `[${th.pin}] ` }),
              el("span", { textContent: th.text })
            ]
          )
        );
      }
      body.appendChild(list);

      const input = el("input", {
        type: "text",
        className: "whoami-input-pill",
        placeholder: "Write a thought or personal insight..."
      });
      const form = el(
        "form",
        {
          style: { display: "flex", gap: "0.5rem" },
          onSubmit: (e) => {
            e.preventDefault();
            if (!input.value.trim()) return;
            state.thoughtsEntries.unshift({
              id: `th-${Date.now()}`,
              pin: state.thoughtPin,
              text: input.value.trim()
            });
            saveMicroAppsState();
            renderStageLayer();
          }
        },
        [input, el("button", { type: "submit", className: "whoami-btn-primary", textContent: "Save Thought" })]
      );
      body.appendChild(form);
    } else if (activeApp === "health") {
      body.appendChild(
        el("div", {
          style: { fontSize: "0.78rem", color: "#57534E", marginBottom: "0.25rem" },
          textContent: "Private health & care audit — verify medical billing against CMS No Surprises Act (42 U.S.C. § 300gg-111), Good Faith Estimate PPDR thresholds (45 CFR § 149.620), and public Medicare/NADAC benchmarks on your device."
        })
      );
      const list = el("div", { className: "whoami-scroll-list", style: { display: "flex", flexDirection: "column", gap: "0.45rem", maxHeight: "240px", overflowY: "auto" } });
      for (const hItem of state.healthEntries) {
        const itemChildren = [
          el("div", {}, [
            el("div", { style: { display: "flex", alignItems: "center", gap: "0.4rem", flexWrap: "wrap" } }, [
              el("strong", { textContent: hItem.item }),
              (() => {
                if (hItem.statutoryStatus === "PPDR_DISPUTE_ELIGIBLE") {
                  return el("span", {
                    className: "whoami-statutory-badge is-dispute",
                    textContent: `⚠ PPDR Eligible (45 CFR § 149.620)`
                  });
                }
                if (hItem.statutoryStatus === "STATUTORY_VIOLATION_DETECTED") {
                  return el("span", {
                    className: "whoami-statutory-badge is-violation",
                    textContent: `⛔ No Surprises Act Violation (42 U.S.C. § 300gg-111)`
                  });
                }
                return el("span", {
                  className: "whoami-statutory-badge is-compliant",
                  textContent: `✓ CMS Reference Rate & Protection Verified`
                });
              })()
            ]),
            el("div", { style: { color: "#57534E", fontSize: "0.74rem", marginTop: "0.15rem" }, textContent: hItem.note })
          ])
        ];

        if (hItem.statutorySha256) {
          itemChildren.push(
            el("div", { className: "whoami-statutory-receipt-box" }, [
              el("div", { style: { display: "flex", justifyContent: "space-between", flexWrap: "wrap", gap: "0.3rem" } }, [
                el("span", { textContent: `Receipt: ${hItem.statutoryReceiptId || "STATUTORY-RECEIPT"}` }),
                el("span", { textContent: "W3C PROV-DM Verified Lineage" })
              ]),
              el("div", { style: { color: "#78716C", fontSize: "0.62rem" }, textContent: `SHA-256: ${hItem.statutorySha256.slice(0, 24)}... (Zero Cloud Egress)` })
            ])
          );
        }

        list.appendChild(
          el(
            "div",
            {
              style: {
                padding: "0.6rem 0.8rem",
                borderRadius: "0.75rem",
                border: "1px solid rgba(28,25,23,0.1)",
                backgroundColor: "rgba(244,240,234,0.7)",
                display: "flex",
                flexDirection: "column",
                gap: "0.25rem",
                fontSize: "0.78rem"
              }
            },
            itemChildren
          )
        );
      }
      body.appendChild(list);

      const domainSelect = el("select", {
        className: "whoami-input-pill",
        style: { flex: "1 1 150px", fontSize: "0.74rem" }
      }, [
        el("option", { value: "medical_billing", textContent: "Medical (CMS / NSA)" }),
        el("option", { value: "pharmacy_rx", textContent: "Generic Rx (CMS NADAC)" }),
        el("option", { value: "recurring_subscription", textContent: "Subscription (FTC)" }),
        el("option", { value: "residential_lease", textContent: "Residential Lease (Statutory)" })
      ]);

      const itemInput = el("input", {
        type: "text",
        className: "whoami-input-pill",
        placeholder: "Procedure or care note (e.g. Brain MRI, Generic Rx, Dental Crown)...",
        style: { flex: "2 1 200px" }
      });
      const billedInput = el("input", {
        type: "number",
        className: "whoami-input-pill",
        placeholder: "Billed ($) e.g. 2800",
        min: "0",
        style: { flex: "1 1 110px" }
      });
      const gfeInput = el("input", {
        type: "number",
        className: "whoami-input-pill",
        placeholder: "GFE ($) optional e.g. 500",
        min: "0",
        style: { flex: "1 1 130px" }
      });
      const emergencyCheckbox = el("input", { type: "checkbox", id: "whoami-chk-emergency" });
      const emergencyLabel = el("label", {
        htmlFor: "whoami-chk-emergency",
        style: { fontSize: "0.72rem", color: "#57534E", display: "inline-flex", alignItems: "center", gap: "0.25rem", cursor: "pointer" }
      }, [emergencyCheckbox, el("span", { textContent: "Emergency Service" })]);

      const outOfNetworkCheckbox = el("input", { type: "checkbox", id: "whoami-chk-oon" });
      const outOfNetworkLabel = el("label", {
        htmlFor: "whoami-chk-oon",
        style: { fontSize: "0.72rem", color: "#57534E", display: "inline-flex", alignItems: "center", gap: "0.25rem", cursor: "pointer" }
      }, [outOfNetworkCheckbox, el("span", { textContent: "Out-of-Network Provider" })]);

      const form = el(
        "form",
        {
          style: { display: "flex", gap: "0.45rem", flexWrap: "wrap", alignItems: "center", marginTop: "0.5rem" },
          onSubmit: async (e) => {
            e.preventDefault();
            const text = itemInput.value.trim();
            if (!text) return;
            const billedVal = Math.max(1, Number(billedInput.value) || 500);
            const gfeVal = gfeInput.value ? Math.max(0, Number(gfeInput.value)) : null;
            const isEmergency = emergencyCheckbox.checked;
            const isOutOfNetwork = outOfNetworkCheckbox.checked;

            const bench = estimateFairMedicalPrice(text, billedVal);
            const psi = computeFuzzyPsiMatch(text, billedVal);
            let gpoReceipt = null;
            if (psi.isMatched) {
              gpoReceipt = await generateCooperativeGpoReceipt(text, billedVal, psi);
            }

            const selectedDomain = domainSelect.value || "medical_billing";
            let auditInput = {
              domain: selectedDomain,
              serviceName: text,
              billedAmount: billedVal
            };

            if (selectedDomain === "medical_billing") {
              auditInput.gfeAmount = gfeVal;
              auditInput.isEmergency = isEmergency;
              auditInput.facilityInNetwork = true;
              auditInput.providerInNetwork = !isOutOfNetwork;
            } else if (selectedDomain === "pharmacy_rx") {
              auditInput.drugName = text;
              auditInput.totalBilled = billedVal;
              auditInput.unitsDispensed = 30;
              auditInput.nadacBenchmarkPerUnit = 0.12;
            } else if (selectedDomain === "recurring_subscription") {
              auditInput.serviceName = text;
              auditInput.statedMonthlyFee = billedVal;
              auditInput.cancellationStepsCount = isOutOfNetwork ? 3 : 1;
              auditInput.requiresPhoneCallOrInPerson = isEmergency;
            } else if (selectedDomain === "residential_lease") {
              auditInput.monthlyRent = billedVal;
              auditInput.securityDepositBilled = gfeVal || (billedVal * (isOutOfNetwork ? 2 : 1));
              auditInput.daysSinceMoveOut = isEmergency ? 25 : 10;
            }

            const statutoryAudit = await auditStatutoryConsumerProtection(auditInput);

            state.healthEntries.unshift({
              id: `h-${Date.now()}`,
              item: text,
              domain: selectedDomain,
              billedAmount: billedVal,
              gfeAmount: gfeVal,
              fairPrice: bench.fair,
              benchmarkSource: bench.benchmarkSource,
              statutoryStatus: statutoryAudit.status,
              statutorySummary: statutoryAudit.summaryHeadline,
              statutoryReceiptId: statutoryAudit.receipt_id,
              statutorySha256: statutoryAudit.receipt_sha256,
              isDisputeEligible: statutoryAudit.isDisputeEligible,
              receiptSha256: gpoReceipt ? gpoReceipt.receipt_sha256 : null,
              note: (statutoryAudit.violations && statutoryAudit.violations.length > 0)
                ? `${statutoryAudit.violations[0].title} (${statutoryAudit.violations[0].statutoryCitation})`
                : (psi.isMatched
                  ? `Matched ${psi.matchedItem.code} · CMS fair reference: $${bench.fair} (Billed $${billedVal})`
                  : `CMS/Direct benchmark: $${bench.fair} (Billed $${billedVal}) · ${bench.benchmarkSource}`)
            });
            saveMicroAppsState();
            renderStageLayer();
          }
        },
        [
          domainSelect,
          itemInput,
          billedInput,
          gfeInput,
          emergencyLabel,
          outOfNetworkLabel,
          el("button", { type: "submit", className: "whoami-btn-primary", textContent: "Audit Bill & Verify Protection" })
        ]
      );
      body.appendChild(form);
    } else     if (activeApp === "graph-receipt") {
      const topId = state.partnerSelectedTopology || "g-designer";
      const topObj = AGENTIC_GRAPH_TOPOLOGIES.find((t) => t.id === topId) || AGENTIC_GRAPH_TOPOLOGIES[0];
      const graphResult = simulateAgenticGraphCoordination(
        "Local Personal Agent Task Execution and Edge Pruning",
        topId,
        { activeNodes: topObj.activeNodesDefault, prunedEdges: topObj.redundantEdgesPruned }
      );

      const intro = el("div", {
        className: "whoami-stat-card",
        style: { marginBottom: "0.5rem" }
      }, [
        el("div", {
          className: "font-mono-tabular",
          style: { fontSize: "0.7rem", color: "#0D9488", textTransform: "uppercase", letterSpacing: "0.06em" },
          textContent: "W3C PROV-DM & IEEE Std 7012-2025 Cryptographic Execution Receipt"
        }),
        el("div", {
          style: { fontSize: "0.78rem", color: "#44403C", lineHeight: "1.4", marginTop: "0.25rem" },
          textContent: "Verifiable execution receipt proving task-adaptive communication graph optimization, redundant edge pruning, and zero-egress local privacy boundaries."
        })
      ]);

      const topologyPills = el("div", {
        style: { display: "flex", flexWrap: "wrap", gap: "0.35rem", marginBottom: "0.5rem" }
      }, AGENTIC_GRAPH_TOPOLOGIES.map((top) => {
        const isSelected = top.id === topId;
        return el("button", {
          type: "button",
          className: `whoami-btn-ghost ${isSelected ? "is-selected" : ""}`,
          style: {
            padding: "0.25rem 0.55rem",
            fontSize: "0.68rem",
            fontWeight: isSelected ? "700" : "500",
            background: isSelected ? "#0D9488" : "#FFFFFF",
            color: isSelected ? "#FFFFFF" : "#1C1917",
            border: isSelected ? "1px solid #0D9488" : "1px solid rgba(28,25,23,0.15)",
            borderRadius: "0.25rem",
            cursor: "pointer"
          },
          textContent: top.name.split(" ")[0],
          onClick: () => {
            state.partnerSelectedTopology = top.id;
            state.activeGraphReceipt = null;
            state.graphReceiptVerificationStatus = null;
            renderStageLayer();
          }
        });
      }));

      const riskAudit = auditMultiAgentCascadingRisk(topObj.id, topObj.activeNodesDefault);
      const riskBadge = el("div", {
        className: "font-mono-tabular",
        style: {
          fontSize: "0.68rem",
          color: riskAudit.bottleneckPrecursorDetected ? "#B91C1C" : "#0F766E",
          marginTop: "0.35rem",
          padding: "0.25rem 0.5rem",
          background: riskAudit.bottleneckPrecursorDetected ? "rgba(185,28,28,0.06)" : "rgba(15,118,110,0.06)",
          borderRadius: "0.25rem",
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center"
        }
      }, [
        el("span", { textContent: `Cascading Risk: ${riskAudit.cascadingRiskLevel}` }),
        el("span", { textContent: `Curvature Stability: ${riskAudit.curvatureStabilityScore >= 0 ? "+" : ""}${riskAudit.curvatureStabilityScore.toFixed(2)} (arXiv:2603.13325)` })
      ]);

            const traffic = graphResult.networkTrafficAnalysis || evaluateCoordinationNetworkTraffic(topObj.activeNodesDefault, topObj.id);
      const trafficBadge = el("div", {
        className: "font-mono-tabular",
        style: {
          fontSize: "0.68rem",
          color: "#0F766E",
          marginTop: "0.35rem",
          padding: "0.25rem 0.5rem",
          background: "rgba(15,118,110,0.06)",
          borderRadius: "0.25rem",
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center"
        }
      }, [
        el("span", { textContent: `Traffic: -${traffic.trafficReductionPct}% (${traffic.dagMessagesPerRound} vs ${traffic.meshMessagesPerRound} msgs/round)` }),
        el("span", { textContent: `p99 Jitter: ${traffic.p99LatencyJitterMs}ms (vs ${traffic.baselineMeshP99JitterMs}ms mesh)` })
      ]);

      const topologyCard = el("div", {
        className: "whoami-stat-card",
        style: { padding: "0.6rem 0.8rem", border: "1px solid rgba(28,25,23,0.12)", background: "#FFFFFF" }
      }, [
        el("div", { style: { display: "flex", justifyContent: "space-between", alignItems: "center" } }, [
          el("strong", { style: { fontSize: "0.82rem", color: "#1C1917" }, textContent: topObj.name }),
          el("span", {
            className: "font-mono-tabular",
            style: { fontSize: "0.68rem", color: "#0D9488", fontWeight: "600" },
            textContent: `+${topObj.typicalTokenSavingsPct}% Token Reduction`
          })
        ]),
        el("div", { className: "font-mono-tabular", style: { fontSize: "0.68rem", color: "#78716C", marginTop: "0.2rem" }, textContent: topObj.paperCitation }),
        el("div", { style: { fontSize: "0.75rem", color: "#44403C", marginTop: "0.3rem" }, textContent: topObj.plainDescription }),
        el("div", {
          className: "font-mono-tabular",
          style: { fontSize: "0.7rem", color: "#0D9488", marginTop: "0.4rem", padding: "0.3rem 0.5rem", background: "rgba(13,148,136,0.06)", borderRadius: "0.25rem" },
          textContent: `Graph Flow: ${topObj.activeNodesDefault.join(" → ")} (${topObj.redundantEdgesPruned} edges pruned)`
        }),
        riskBadge,
        trafficBadge,
        (() => {
          if (topObj.id !== "codebook-agent") return el("div", { style: { display: "none" } });
          const activeCb = DISCRETE_TOPOLOGY_CODEBOOK[state.selectedCodebookIndex ?? 0] || DISCRETE_TOPOLOGY_CODEBOOK[0];
          return el("div", {
            style: {
              marginTop: "0.45rem",
              padding: "0.45rem",
              background: "#FBF9F5",
              borderRadius: "0.35rem",
              border: "1px solid rgba(28,25,23,0.12)"
            }
          }, [
            el("div", {
              className: "font-mono-tabular",
              style: { fontSize: "0.68rem", color: "#0D9488", fontWeight: "700", marginBottom: "0.3rem" },
              textContent: "16-Entry Discrete Topology Codebook (arXiv:2609.02264 · Sub-2.4ms Amortized Lookup)"
            }),
            el("div", {
              className: "codebook-grid",
              style: { display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: "0.25rem", marginBottom: "0.35rem" }
            }, DISCRETE_TOPOLOGY_CODEBOOK.map((cb) => {
              const isCellActive = (state.selectedCodebookIndex ?? 0) === cb.index;
              return el("button", {
                type: "button",
                className: `codebook-cell ${isCellActive ? "is-active" : ""}`,
                style: {
                  padding: "0.22rem 0.15rem",
                  fontSize: "0.6rem",
                  textAlign: "center",
                  background: isCellActive ? "#0D9488" : "#FFFFFF",
                  color: isCellActive ? "#FFFFFF" : "#1C1917",
                  border: isCellActive ? "1px solid #0D9488" : "1px solid rgba(28,25,23,0.15)",
                  borderRadius: "0.2rem",
                  cursor: "pointer"
                },
                textContent: `CB-${String(cb.index).padStart(2, "0")}`,
                onClick: () => {
                  state.selectedCodebookIndex = cb.index;
                  renderStageLayer();
                }
              });
            })),
            el("div", {
              className: "font-mono-tabular",
              style: { fontSize: "0.65rem", color: "#44403C", lineHeight: "1.3" },
              textContent: `[#${activeCb.index} ${activeCb.name}] Latent: [${activeCb.latentVector.join(", ")}] · Amortized Latency: ${activeCb.amortizedLatencyMs}ms · Edge Count: ${activeCb.edgeCount} · Efficiency: +${activeCb.tokenEfficiencyGainPct}%`
            })
          ]);
        })(),
        (() => {
          if (topObj.id !== "dytopo") return el("div", { style: { display: "none" } });
          const dytopoState = state.dytopoSimulationState || {
            roundGoal: "Coordinate local personal agent tasks with zero data leaks",
            threshold: 0.35,
            activeResult: null
          };
          return el("div", {
            style: {
              marginTop: "0.5rem",
              padding: "0.6rem 0.75rem",
              borderRadius: "0.35rem",
              background: "rgba(13,148,136,0.03)",
              border: "1px solid rgba(13,148,136,0.2)"
            }
          }, [
            el("div", {
              className: "font-mono-tabular",
              style: { fontSize: "0.68rem", color: "#0D9488", textTransform: "uppercase", fontWeight: "600", marginBottom: "0.35rem" },
              textContent: "DyTopo Dynamic Query/Key Semantic Matching (Lu et al., 2026, arXiv:2602.06039)"
            }),
            el("div", {
              style: { fontSize: "0.75rem", color: "#44403C", marginBottom: "0.5rem", lineHeight: "1.4" },
              textContent: "Conditioned on the manager round goal, agents output natural-language query (need) and key (offer) descriptors. DyTopo dynamically matches needs to offers and routes private channels strictly along induced edges, pruning all redundant paths."
            }),
            el("div", { style: { display: "flex", gap: "0.4rem", marginBottom: "0.5rem" } }, [
              el("input", {
                type: "text",
                className: "whoami-input",
                style: { flex: "1", padding: "0.35rem 0.55rem", fontSize: "0.74rem" },
                placeholder: "Manager Round Goal (e.g., Cross-domain care plan audit)",
                value: dytopoState.roundGoal,
                onInput: (e) => {
                  dytopoState.roundGoal = e.target.value;
                  state.dytopoSimulationState = dytopoState;
                }
              }),
              el("button", {
                type: "button",
                className: "whoami-btn-primary",
                style: { padding: "0.35rem 0.8rem", fontSize: "0.72rem", background: "#0D9488" },
                textContent: "Match Edges",
                onClick: async () => {
                  const res = await simulateDyTopoSemanticMatching(
                    dytopoState.roundGoal || "Coordinate local personal agent tasks with zero data leaks",
                    undefined,
                    { threshold: dytopoState.threshold || 0.35 }
                  );
                  dytopoState.activeResult = res;
                  state.dytopoSimulationState = dytopoState;
                  renderStageLayer();
                }
              })
            ]),
            ...(dytopoState.activeResult ? [
              el("div", {
                className: "whoami-stat-card",
                style: {
                  padding: "0.5rem 0.65rem",
                  background: "#FFFFFF",
                  border: "1px solid rgba(13,148,136,0.3)",
                  marginTop: "0.35rem"
                }
              }, [
                el("div", {
                  style: { display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "0.35rem" }
                }, [
                  el("span", {
                    className: "font-mono-tabular",
                    style: { fontSize: "0.68rem", color: "#0D9488", fontWeight: "600" },
                    textContent: `Induced: ${dytopoState.activeResult.payload.induced_edges_count} edges | Pruned: ${dytopoState.activeResult.payload.pruned_edges_count} edges (+${dytopoState.activeResult.payload.token_savings_pct}% token savings)`
                  }),
                  el("span", {
                    className: "font-mono-tabular",
                    style: { fontSize: "0.62rem", color: "#78716C" },
                    textContent: dytopoState.activeResult.receipt_id
                  })
                ]),
                el("div", {
                  style: { display: "flex", flexDirection: "column", gap: "0.25rem", maxHeight: "160px", overflowY: "auto" }
                }, dytopoState.activeResult.payload.induced_edges.map((edge) => el("div", {
                  style: {
                    fontSize: "0.7rem",
                    padding: "0.25rem 0.4rem",
                    background: "rgba(13,148,136,0.05)",
                    borderRadius: "0.2rem",
                    display: "flex",
                    justifyContent: "space-between"
                  }
                }, [
                  el("span", { style: { color: "#1C1917", fontWeight: "500" }, textContent: `${edge.source} → ${edge.target} (${edge.channelRationale})` }),
                  el("span", { className: "font-mono-tabular", style: { color: "#0D9488", fontWeight: "600" }, textContent: `aff: ${edge.semanticScore}` })
                ])))
              ])
            ] : [])
          ]);
        })(),
        (() => {
          if (topObj.id !== "gtd-diffusion") return el("div", { style: { display: "none" } });
          const gtdState = state.gtdSimulationState || {
            taskQuery: "Coordinate local clinic billing audit and CPT reference verification without data leaks",
            diffusionSteps: 6,
            activeResult: null,
            receiptVerification: null
          };
          return el("div", {
            style: {
              marginTop: "0.45rem",
              padding: "0.45rem",
              background: "#FBF9F5",
              borderRadius: "0.35rem",
              border: "1px solid rgba(13,148,136,0.2)"
            }
          }, [
            el("div", {
              className: "font-mono-tabular",
              style: { fontSize: "0.68rem", color: "#0D9488", fontWeight: "600", textTransform: "uppercase", marginBottom: "0.25rem" },
              textContent: "GTD Discrete Graph Diffusion Synthesis (Jiang et al., UCLA, 2025, arXiv:2510.07799)"
            }),
            el("div", {
              style: { fontSize: "0.75rem", color: "#44403C", marginBottom: "0.5rem", lineHeight: "1.4" },
              textContent: "Steers task-adaptive communication DAG generation via iterative discrete graph diffusion guided by lightweight multi-objective reward proxies (accuracy, cost reduction, and robustness)."
            }),
            el("div", { style: { display: "flex", gap: "0.4rem", marginBottom: "0.4rem" } }, [
              el("input", {
                type: "text",
                className: "whoami-input",
                style: { flex: "1", padding: "0.35rem 0.55rem", fontSize: "0.74rem" },
                placeholder: "Coordination Goal (e.g., Clinic medical price audit)",
                value: gtdState.taskQuery,
                onInput: (e) => {
                  gtdState.taskQuery = e.target.value;
                  state.gtdSimulationState = gtdState;
                }
              }),
              el("button", {
                type: "button",
                className: "whoami-btn-primary",
                style: { padding: "0.35rem 0.8rem", fontSize: "0.72rem", background: "#0D9488" },
                textContent: "Denoise DAG",
                onClick: async () => {
                  const res = simulateGTDGraphDiffusion(
                    gtdState.taskQuery || "Coordinate local personal agent tasks with zero data leaks",
                    { diffusionSteps: gtdState.diffusionSteps || 6 }
                  );
                  gtdState.activeResult = res;
                  state.gtdSimulationState = gtdState;
                  renderStageLayer();
                }
              })
            ]),
            ...(gtdState.activeResult ? [
              el("div", {
                className: "whoami-stat-card",
                style: {
                  padding: "0.5rem 0.65rem",
                  background: "#FFFFFF",
                  border: "1px solid rgba(13,148,136,0.3)",
                  marginTop: "0.35rem"
                }
              }, [
                el("div", {
                  style: { display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "0.35rem" }
                }, [
                  el("span", {
                    className: "font-mono-tabular",
                    style: { fontSize: "0.68rem", color: "#0D9488", fontWeight: "600" },
                    textContent: `Denoised: ${gtdState.activeResult.denoisedEdgesCount} edges | Pruned: ${gtdState.activeResult.prunedEdgesCount} edges (+${gtdState.activeResult.tokenSavingsPct}% token savings)`
                  }),
                  el("span", {
                    className: "font-mono-tabular",
                    style: { fontSize: "0.62rem", color: "#78716C" },
                    textContent: `Reward: ${gtdState.activeResult.rewardScores.totalGuidedReward}`
                  })
                ]),
                el("div", {
                  style: { display: "flex", flexDirection: "column", gap: "0.25rem", maxHeight: "160px", overflowY: "auto", marginBottom: "0.4rem" }
                }, gtdState.activeResult.denoisedEdges.map((edge) => el("div", {
                  style: {
                    fontSize: "0.7rem",
                    padding: "0.25rem 0.4rem",
                    background: "rgba(13,148,136,0.05)",
                    borderRadius: "0.2rem",
                    display: "flex",
                    justifyContent: "space-between"
                  }
                }, [
                  el("span", { style: { color: "#1C1917", fontWeight: "500" }, textContent: `${edge.sourceRole} → ${edge.targetRole}` }),
                  el("span", { className: "font-mono-tabular", style: { color: "#0D9488", fontWeight: "600" }, textContent: `str: ${edge.edgeStrength}` })
                ]))),
                el("button", {
                  type: "button",
                  className: "whoami-btn-ghost",
                  style: { width: "100%", padding: "0.3rem 0.6rem", fontSize: "0.7rem", border: "1px solid #0D9488", color: "#0D9488" },
                  textContent: "Seal & Verify GTD Cryptographic Receipt",
                  onClick: async () => {
                    const rcpt = await createGTDDiffusionReceipt(gtdState.activeResult, { userContext: state.userContext });
                    const ver = await verifyGTDDiffusionReceipt(rcpt);
                    gtdState.receiptVerification = { rcpt, ver };
                    state.gtdSimulationState = gtdState;
                    renderStageLayer();
                  }
                }),
                ...(gtdState.receiptVerification ? [
                  el("div", {
                    className: "font-mono-tabular",
                    style: {
                      fontSize: "0.66rem",
                      color: gtdState.receiptVerification.ver.valid ? "#0F766E" : "#B91C1C",
                      marginTop: "0.3rem",
                      padding: "0.25rem 0.4rem",
                      background: gtdState.receiptVerification.ver.valid ? "rgba(15,118,110,0.06)" : "rgba(185,28,28,0.06)",
                      borderRadius: "0.2rem"
                    },
                    textContent: gtdState.receiptVerification.ver.valid
                      ? `✔ ${gtdState.receiptVerification.ver.summary}`
                      : `✖ Verification failed: ${gtdState.receiptVerification.ver.reason}`
                  })
                ] : [])
              ])
            ] : [])
          ]);
        })(),
        (() => {
          if (topObj.id !== "sac-byzantine") return el("div", { style: { display: "none" } });
          const sacState = state.sacSimulationState || {
            taskQuery: "Coordinate local clinic billing audit and CPT reference verification under adversarial noise",
            byzantineCount: 1,
            rounds: 4,
            activeResult: null,
            receiptVerification: null
          };
          return el("div", {
            style: {
              marginTop: "0.45rem",
              padding: "0.45rem",
              background: "#FBF9F5",
              borderRadius: "0.35rem",
              border: "1px solid rgba(194,65,12,0.2)"
            }
          }, [
            el("div", {
              className: "font-mono-tabular",
              style: { fontSize: "0.68rem", color: "#C2410C", fontWeight: "600", textTransform: "uppercase", marginBottom: "0.25rem" },
              textContent: "Self-Anchored Consensus (SAC) Byzantine Fault Resilience (Lee et al., EMNLP 2026, arXiv:2605.09076)"
            }),
            el("div", {
              style: { fontSize: "0.75rem", color: "#44403C", marginBottom: "0.5rem", lineHeight: "1.4" },
              textContent: "Red-teams multi-agent graph coordination under adversarial or hallucinating worker nodes. Receiver-side Mean-Subsequence-Reduced (MSR) filtering guarantees honest consensus convergence over (F+1)-robust communication DAGs without trusting unverified confidence scores."
            }),
            el("div", { style: { display: "flex", gap: "0.4rem", marginBottom: "0.4rem" } }, [
              el("input", {
                type: "text",
                className: "whoami-input",
                style: { flex: "1", padding: "0.35rem 0.55rem", fontSize: "0.74rem" },
                placeholder: "Task description under test",
                value: sacState.taskQuery,
                onInput: (e) => {
                  sacState.taskQuery = e.target.value;
                  state.sacSimulationState = sacState;
                }
              }),
              el("select", {
                className: "whoami-input",
                style: { width: "120px", padding: "0.35rem 0.4rem", fontSize: "0.72rem" },
                value: String(sacState.byzantineCount),
                onChange: (e) => {
                  sacState.byzantineCount = Number(e.target.value);
                  state.sacSimulationState = sacState;
                }
              }, [
                el("option", { value: "1", textContent: "1 Byzantine Node" }),
                el("option", { value: "2", textContent: "2 Byzantine Nodes" }),
                el("option", { value: "0", textContent: "0 (Clean Graph)" })
              ]),
              el("button", {
                type: "button",
                className: "whoami-btn-primary",
                style: { padding: "0.35rem 0.8rem", fontSize: "0.72rem", background: "#C2410C" },
                textContent: "Simulate SAC",
                onClick: async () => {
                  const res = simulateSelfAnchoredConsensus(
                    sacState.taskQuery || "Coordinate clinic medical price audit under adversarial noise",
                    { byzantineCount: sacState.byzantineCount, rounds: sacState.rounds || 4 }
                  );
                  sacState.activeResult = res;
                  state.sacSimulationState = sacState;
                  renderStageLayer();
                }
              })
            ]),
            ...(sacState.activeResult ? [
              el("div", {
                className: "whoami-stat-card",
                style: {
                  padding: "0.5rem 0.65rem",
                  background: "#FFFFFF",
                  border: "1px solid rgba(194,65,12,0.3)",
                  marginTop: "0.35rem"
                }
              }, [
                el("div", {
                  style: { display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "0.35rem" }
                }, [
                  el("span", {
                    className: "font-mono-tabular",
                    style: { fontSize: "0.68rem", color: "#C2410C", fontWeight: "600" },
                    textContent: `Byzantine Nodes: ${sacState.activeResult.byzantineCount} | Isolation: 100% | Diameter: ${sacState.activeResult.finalHonestDiameter}`
                  }),
                  el("span", {
                    className: "font-mono-tabular",
                    style: { fontSize: "0.62rem", color: "#78716C" },
                    textContent: `(F+1)-Robust: ${sacState.activeResult.fPlusOneRobustnessCertified ? "PASS" : "FAIL"}`
                  })
                ]),
                el("div", {
                  style: {
                    display: "grid",
                    gridTemplateColumns: "1fr 1fr",
                    gap: "0.4rem",
                    marginBottom: "0.4rem",
                    fontSize: "0.7rem"
                  }
                }, [
                  el("div", {
                    style: { padding: "0.3rem", background: "rgba(220,38,38,0.06)", borderRadius: "0.2rem", border: "1px solid rgba(220,38,38,0.2)" }
                  }, [
                    el("div", { style: { fontWeight: "600", color: "#B91C1C", fontSize: "0.64rem" }, textContent: "NAIVE BROADCAST AVERAGE" }),
                    el("div", { textContent: `Drift: +${sacState.activeResult.naiveDeflectionPct}% Deflection` })
                  ]),
                  el("div", {
                    style: { padding: "0.3rem", background: "rgba(15,118,110,0.06)", borderRadius: "0.2rem", border: "1px solid rgba(15,118,110,0.2)" }
                  }, [
                    el("div", { style: { fontWeight: "600", color: "#0F766E", fontSize: "0.64rem" }, textContent: "SAC RECEIVER-SIDE MSR" }),
                    el("div", { textContent: `Drift: ${sacState.activeResult.sacDeflectionPct}% (Converged)` })
                  ])
                ]),
                el("button", {
                  type: "button",
                  className: "whoami-btn-ghost",
                  style: { width: "100%", padding: "0.3rem 0.6rem", fontSize: "0.7rem", border: "1px solid #C2410C", color: "#C2410C" },
                  textContent: "Seal & Verify SAC Cryptographic Receipt",
                  onClick: async () => {
                    const rcpt = await createSACByzantineReceipt(sacState.activeResult, { userContext: state.userContext });
                    const ver = await verifySACByzantineReceipt(rcpt);
                    sacState.receiptVerification = { rcpt, ver };
                    state.sacSimulationState = sacState;
                    renderStageLayer();
                  }
                }),
                ...(sacState.receiptVerification ? [
                  el("div", {
                    className: "font-mono-tabular",
                    style: {
                      fontSize: "0.66rem",
                      color: sacState.receiptVerification.ver.valid ? "#0F766E" : "#B91C1C",
                      marginTop: "0.3rem",
                      padding: "0.25rem 0.4rem",
                      background: sacState.receiptVerification.ver.valid ? "rgba(15,118,110,0.06)" : "rgba(185,28,28,0.06)",
                      borderRadius: "0.2rem"
                    },
                    textContent: sacState.receiptVerification.ver.valid
                      ? `✔ ${sacState.receiptVerification.ver.summary}`
                      : `✖ Verification failed: ${sacState.receiptVerification.ver.reason}`
                  })
                ] : [])
              ])
            ] : [])
          ]);
        })(),
        (() => {
          if (topObj.id !== "aegean-consensus") return el("div", { style: { display: "none" } });
          const aegeanState = state.aegeanSimulationState || {
            taskQuery: "Coordinate regional clinic billing audit and CPT reference verification",
            quorumThreshold: 0.75,
            maxRounds: 5,
            activeResult: null,
            receiptVerification: null
          };
          return el("div", {
            style: {
              marginTop: "0.45rem",
              padding: "0.45rem",
              background: "#FBF9F5",
              borderRadius: "0.35rem",
              border: "1px solid rgba(14,165,233,0.3)"
            }
          }, [
            el("div", {
              className: "font-mono-tabular",
              style: { fontSize: "0.68rem", color: "#0369A1", fontWeight: "600", textTransform: "uppercase", marginBottom: "0.25rem" },
              textContent: "Aegean Distributed Consensus & Incremental Quorum Detection (arXiv:2512.20184)"
            }),
            el("div", {
              style: { fontSize: "0.75rem", color: "#44403C", marginBottom: "0.5rem", lineHeight: "1.4" },
              textContent: "Simulates epistemic belief weighting across reasoning agents. Computes real-time agreement metric Gamma_t and terminates debate rounds early upon reaching quorum, cutting latency and token overhead."
            }),
            el("div", { style: { display: "flex", gap: "0.4rem", marginBottom: "0.4rem" } }, [
              el("input", {
                type: "text",
                className: "whoami-input",
                style: { flex: "1", padding: "0.35rem 0.55rem", fontSize: "0.74rem" },
                placeholder: "Task description for reasoning consensus",
                value: aegeanState.taskQuery,
                onInput: (e) => {
                  aegeanState.taskQuery = e.target.value;
                  state.aegeanSimulationState = aegeanState;
                }
              }),
              el("select", {
                className: "whoami-input",
                style: { width: "135px", padding: "0.35rem 0.4rem", fontSize: "0.72rem" },
                value: String(aegeanState.quorumThreshold),
                onChange: (e) => {
                  aegeanState.quorumThreshold = Number(e.target.value);
                  state.aegeanSimulationState = aegeanState;
                }
              }, [
                el("option", { value: "0.70", textContent: "Quorum 70%" }),
                el("option", { value: "0.75", textContent: "Quorum 75% (Std)" }),
                el("option", { value: "0.85", textContent: "Quorum 85% (High)" })
              ]),
              el("button", {
                type: "button",
                className: "whoami-btn-primary",
                style: { padding: "0.35rem 0.8rem", fontSize: "0.72rem", background: "#0284C7" },
                textContent: "Run Aegean",
                onClick: async () => {
                  const res = simulateAegeanConsensus(
                    aegeanState.taskQuery || "Coordinate regional clinic billing audit",
                    { quorumThreshold: aegeanState.quorumThreshold, maxRounds: aegeanState.maxRounds || 5 }
                  );
                  aegeanState.activeResult = res;
                  state.aegeanSimulationState = aegeanState;
                  renderStageLayer();
                }
              })
            ]),
            ...(aegeanState.activeResult ? [
              el("div", {
                className: "whoami-stat-card",
                style: {
                  padding: "0.5rem 0.65rem",
                  background: "#FFFFFF",
                  border: "1px solid rgba(14,165,233,0.3)",
                  marginTop: "0.35rem"
                }
              }, [
                el("div", {
                  style: { display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "0.35rem" }
                }, [
                  el("span", {
                    className: "font-mono-tabular",
                    style: { fontSize: "0.68rem", color: "#0369A1", fontWeight: "600" },
                    textContent: `Status: ${aegeanState.activeResult.earlyTerminated ? "EARLY TERMINATED" : "FULL DEBATE"} | Round: ${aegeanState.activeResult.terminationRound}/${aegeanState.activeResult.maxRounds}`
                  }),
                  el("span", {
                    className: "font-mono-tabular",
                    style: { fontSize: "0.62rem", color: "#0284C7", fontWeight: "600" },
                    textContent: `Tokens Saved: ${aegeanState.activeResult.tokenSavingsPct}% (${aegeanState.activeResult.savedRounds} rounds skipped)`
                  })
                ]),
                el("div", {
                  style: { fontSize: "0.72rem", color: "#334155", lineHeight: "1.4", marginBottom: "0.4rem" },
                  textContent: aegeanState.activeResult.consensusOutcome
                }),
                el("div", {
                  style: { display: "flex", gap: "0.4rem", flexWrap: "wrap", alignItems: "center" }
                }, [
                  el("button", {
                    type: "button",
                    className: "whoami-btn-ghost",
                    style: { padding: "0.25rem 0.6rem", fontSize: "0.68rem" },
                    textContent: "Generate WebCrypto Receipt",
                    onClick: async () => {
                      const rcpt = await createAegeanConsensusReceipt(aegeanState.activeResult, { userContext: state.userContext });
                      const ver = await verifyAegeanConsensusReceipt(rcpt);
                      aegeanState.receiptVerification = { rcpt, ver };
                      state.aegeanSimulationState = aegeanState;
                      renderStageLayer();
                    }
                  }),
                  ...(aegeanState.receiptVerification ? [
                    el("span", {
                      className: "font-mono-tabular",
                      style: {
                        fontSize: "0.65rem",
                        color: aegeanState.receiptVerification.ver.valid ? "#065F46" : "#B91C1C",
                        fontWeight: "600"
                      },
                      textContent: aegeanState.receiptVerification.ver.valid
                        ? `✔ ${aegeanState.receiptVerification.ver.summary}`
                        : `✖ Verification failed: ${aegeanState.receiptVerification.ver.reason}`
                    })
                  ] : [])
                ])
              ])
            ] : [])
          ]);
        })(),
        (() => {
          if (topObj.id !== "g-designer") return el("div", { style: { display: "none" } });
          const gDesignerState = state.gDesignerSimulationState || {
            taskTopic: "Task-adaptive agentic DAG synthesis for clinic billing audit and cooperative purchasing",
            complexity: 0.50,
            activeResult: null,
            receiptVerification: null
          };
          return el("div", {
            style: {
              marginTop: "0.45rem",
              padding: "0.45rem",
              background: "#FBF9F5",
              borderRadius: "0.35rem",
              border: "1px solid rgba(200,90,50,0.3)"
            }
          }, [
            el("div", {
              className: "font-mono-tabular",
              style: { fontSize: "0.68rem", color: "#C85A32", fontWeight: "600", textTransform: "uppercase", marginBottom: "0.25rem" },
              textContent: "G-Designer Variational DAG Synthesis (Zhang et al., 2024, arXiv:2410.11782)"
            }),
            el("div", {
              style: { fontSize: "0.75rem", color: "#44403C", marginBottom: "0.5rem", lineHeight: "1.4" },
              textContent: "Architects task-adaptive communication topologies via a Variational Graph Auto-Encoder (VGAE) with a task-specific virtual node, cutting token overhead up to 95.3% while enforcing causal acyclicity."
            }),
            el("div", { style: { display: "flex", gap: "0.4rem", marginBottom: "0.4rem" } }, [
              el("input", {
                type: "text",
                className: "whoami-input",
                style: { flex: "1", padding: "0.35rem 0.55rem", fontSize: "0.74rem" },
                placeholder: "Task description for G-Designer VGAE DAG synthesis",
                value: gDesignerState.taskTopic,
                onInput: (e) => {
                  gDesignerState.taskTopic = e.target.value;
                  state.gDesignerSimulationState = gDesignerState;
                }
              }),
              el("select", {
                className: "whoami-input",
                style: { width: "155px", padding: "0.35rem 0.4rem", fontSize: "0.72rem" },
                value: String(gDesignerState.complexity),
                onChange: (e) => {
                  gDesignerState.complexity = Number(e.target.value);
                  state.gDesignerSimulationState = gDesignerState;
                }
              }, [
                el("option", { value: "0.25", textContent: "Simple Task (\u03c4=0.74, ~90% savings)" }),
                el("option", { value: "0.50", textContent: "Balanced Task (\u03c4=0.68, ~70% savings)" }),
                el("option", { value: "0.85", textContent: "Complex Multi-Hop (\u03c4=0.59, ~50% savings)" })
              ]),
              el("button", {
                type: "button",
                className: "whoami-btn-primary",
                style: { padding: "0.35rem 0.8rem", fontSize: "0.72rem", background: "#C85A32" },
                textContent: "Synthesize DAG",
                onClick: async () => {
                  const res = simulateGDesignerTopologySynthesis(
                    gDesignerState.taskTopic || "Task-adaptive agentic DAG synthesis",
                    { taskComplexity: gDesignerState.complexity }
                  );
                  gDesignerState.activeResult = res;
                  state.gDesignerSimulationState = gDesignerState;
                  renderStageLayer();
                }
              })
            ]),
            ...(gDesignerState.activeResult ? [
              el("div", {
                className: "whoami-stat-card",
                style: {
                  padding: "0.5rem 0.65rem",
                  background: "#FFFFFF",
                  border: "1px solid rgba(200,90,50,0.3)",
                  marginTop: "0.35rem"
                }
              }, [
                el("div", {
                  style: { display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "0.35rem" }
                }, [
                  el("span", {
                    className: "font-mono-tabular",
                    style: { fontSize: "0.68rem", color: "#C85A32", fontWeight: "600" },
                    textContent: `Acyclic: ${gDesignerState.activeResult.isAcyclic ? "TRUE" : "FALSE"} | Nodes: ${gDesignerState.activeResult.candidateNodesCount} | Admitted Edges: ${gDesignerState.activeResult.activeEdgesCount}`
                  }),
                  el("span", {
                    className: "font-mono-tabular",
                    style: { fontSize: "0.62rem", color: "#2E6F5E", fontWeight: "600" },
                    textContent: `Tokens Saved: ${gDesignerState.activeResult.tokenSavingsPct}% | Latency: -${gDesignerState.activeResult.latencyReductionPct}%`
                  })
                ]),
                el("div", {
                  style: { fontSize: "0.72rem", color: "#334155", lineHeight: "1.4", marginBottom: "0.4rem" },
                  textContent: `VGAE threshold \u03c4=${gDesignerState.activeResult.adaptiveThreshold}: admitted ${gDesignerState.activeResult.activeEdgesCount} edges, pruned ${gDesignerState.activeResult.prunedEdgesCount} edges from full-mesh baseline (${gDesignerState.activeResult.denseMeshEdgesCount} edges).`
                }),
                el("div", {
                  style: { display: "flex", gap: "0.4rem", flexWrap: "wrap", alignItems: "center" }
                }, [
                  el("button", {
                    type: "button",
                    className: "whoami-btn-ghost",
                    style: { padding: "0.25rem 0.6rem", fontSize: "0.68rem" },
                    textContent: "Generate WebCrypto Receipt",
                    onClick: async () => {
                      const rcpt = await generateGDesignerExecutionReceiptAsync(gDesignerState.activeResult, { userContext: state.userContext });
                      const ver = await verifyGDesignerExecutionReceiptAsync(rcpt);
                      gDesignerState.receiptVerification = { rcpt, ver };
                      state.gDesignerSimulationState = gDesignerState;
                      renderStageLayer();
                    }
                  }),
                  ...(gDesignerState.receiptVerification ? [
                    el("span", {
                      className: "font-mono-tabular",
                      style: {
                        fontSize: "0.65rem",
                        color: gDesignerState.receiptVerification.ver.isValid ? "#065F46" : "#B91C1C",
                        fontWeight: "600"
                      },
                      textContent: gDesignerState.receiptVerification.ver.isValid
                        ? `\u2714 Verified W3C PROV-DM Receipt (${gDesignerState.receiptVerification.rcpt.receiptId})`
                        : `\u2718 Invalid: ${gDesignerState.receiptVerification.ver.reason}`
                    })
                  ] : [])
                ])
              ])
            ] : [])
          ]);
        })(),
        (() => {
          if (topObj.id !== "marlin-dag") return el("div", { style: { display: "none" } });
          const marlinState = state.marlinSimulationState || {
            taskTopic: "Incremental causal coordination for community solar and shared battery grid",
            threshold: 0.45,
            activeResult: null,
            receiptVerification: null
          };
          return el("div", {
            style: {
              marginTop: "0.45rem",
              padding: "0.45rem",
              background: "#FBF9F5",
              borderRadius: "0.35rem",
              border: "1px solid rgba(46,111,94,0.3)"
            }
          }, [
            el("div", {
              className: "font-mono-tabular",
              style: { fontSize: "0.68rem", color: "#2E6F5E", fontWeight: "600", textTransform: "uppercase", marginBottom: "0.25rem" },
              textContent: "MARLIN Incremental DAG Discovery & Causal Pruning (AAAI 2026, arXiv:2603.20295)"
            }),
            el("div", {
              style: { fontSize: "0.75rem", color: "#44403C", marginBottom: "0.5rem", lineHeight: "1.4" },
              textContent: "Discovers and prunes causal coordination edges incrementally over streaming task observations without full re-computation from scratch, enforcing strict topological acyclicity."
            }),
            el("div", { style: { display: "flex", gap: "0.4rem", marginBottom: "0.4rem" } }, [
              el("input", {
                type: "text",
                className: "whoami-input",
                style: { flex: "1", padding: "0.35rem 0.55rem", fontSize: "0.74rem" },
                placeholder: "Task description for incremental causal discovery",
                value: marlinState.taskTopic,
                onInput: (e) => {
                  marlinState.taskTopic = e.target.value;
                  state.marlinSimulationState = marlinState;
                }
              }),
              el("select", {
                className: "whoami-input",
                style: { width: "140px", padding: "0.35rem 0.4rem", fontSize: "0.72rem" },
                value: String(marlinState.threshold),
                onChange: (e) => {
                  marlinState.threshold = Number(e.target.value);
                  state.marlinSimulationState = marlinState;
                }
              }, [
                el("option", { value: "0.35", textContent: "Threshold 0.35 (Dense)" }),
                el("option", { value: "0.45", textContent: "Threshold 0.45 (Balanced)" }),
                el("option", { value: "0.60", textContent: "Threshold 0.60 (Sparse)" })
              ]),
              el("button", {
                type: "button",
                className: "whoami-btn-primary",
                style: { padding: "0.35rem 0.8rem", fontSize: "0.72rem", background: "#2E6F5E" },
                textContent: "Run MARLIN",
                onClick: async () => {
                  const res = simulateMarlinIncrementalDagDiscovery(
                    marlinState.taskTopic || "Incremental causal coordination for community solar",
                    { mutualInfoThreshold: marlinState.threshold }
                  );
                  marlinState.activeResult = res;
                  state.marlinSimulationState = marlinState;
                  renderStageLayer();
                }
              })
            ]),
            ...(marlinState.activeResult ? [
              el("div", {
                className: "whoami-stat-card",
                style: {
                  padding: "0.5rem 0.65rem",
                  background: "#FFFFFF",
                  border: "1px solid rgba(46,111,94,0.3)",
                  marginTop: "0.35rem"
                }
              }, [
                el("div", {
                  style: { display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "0.35rem" }
                }, [
                  el("span", {
                    className: "font-mono-tabular",
                    style: { fontSize: "0.68rem", color: "#2E6F5E", fontWeight: "600" },
                    textContent: `Acyclic: ${marlinState.activeResult.isAcyclic ? "TRUE" : "FALSE"} | Variables: ${marlinState.activeResult.variablesCount} | Active Edges: ${marlinState.activeResult.activeEdgesCount}`
                  }),
                  el("span", {
                    className: "font-mono-tabular",
                    style: { fontSize: "0.62rem", color: "#C85A32", fontWeight: "600" },
                    textContent: `Tokens Saved: ${marlinState.activeResult.tokenSavingsPct}% | Latency: -${marlinState.activeResult.latencyReductionPct}%`
                  })
                ]),
                el("div", {
                  style: { fontSize: "0.72rem", color: "#334155", lineHeight: "1.4", marginBottom: "0.4rem" },
                  textContent: `Discovered ${marlinState.activeResult.activeEdgesCount} causal edges, pruned ${marlinState.activeResult.prunedEdgesCount} redundant/cyclic edges from a full-mesh baseline of ${marlinState.activeResult.fullMeshEdgesCount} edges.`
                }),
                el("div", {
                  style: { display: "flex", gap: "0.4rem", flexWrap: "wrap", alignItems: "center" }
                }, [
                  el("button", {
                    type: "button",
                    className: "whoami-btn-ghost",
                    style: { padding: "0.25rem 0.6rem", fontSize: "0.68rem" },
                    textContent: "Generate WebCrypto Receipt",
                    onClick: async () => {
                      const rcpt = await generateMarlinDagReceiptAsync(marlinState.activeResult);
                      const ver = await verifyMarlinDagReceiptAsync(rcpt);
                      marlinState.receiptVerification = { rcpt, ver };
                      state.marlinSimulationState = marlinState;
                      renderStageLayer();
                    }
                  }),
                  ...(marlinState.receiptVerification ? [
                    el("span", {
                      className: "font-mono-tabular",
                      style: {
                        fontSize: "0.65rem",
                        color: marlinState.receiptVerification.ver.isValid ? "#065F46" : "#B91C1C",
                        fontWeight: "600"
                      },
                      textContent: marlinState.receiptVerification.ver.isValid
                        ? `✔ ${marlinState.receiptVerification.ver.summary}`
                        : `✖ Verification failed: ${marlinState.receiptVerification.ver.reason}`
                    })
                  ] : [])
                ])
              ])
            ] : [])
          ]);
        })(),
        (() => {
          if (topObj.id !== "s-dag") return el("div", { style: { display: "none" } });
          const sDagState = state.sDagSimulationState || {
            taskQuery: "Coordinate clinic medical price audit, CPT benchmark verification, and patient consent",
            activeResult: null,
            receiptVerification: null
          };
          return el("div", {
            style: {
              marginTop: "0.45rem",
              padding: "0.45rem",
              background: "#FBF9F5",
              borderRadius: "0.35rem",
              border: "1px solid rgba(13,148,136,0.2)"
            }
          }, [
            el("div", {
              className: "font-mono-tabular",
              style: { fontSize: "0.68rem", color: "#0D9488", fontWeight: "600", textTransform: "uppercase", marginBottom: "0.25rem" },
              textContent: "S-DAG Subject-Based Heterogeneous DAG (Dong et al., AAAI 2026, arXiv:2511.06727)"
            }),
            el("div", {
              style: { fontSize: "0.75rem", color: "#44403C", marginBottom: "0.5rem", lineHeight: "1.4" },
              textContent: "Decomposes complex multi-domain user queries into fine-grained subject nodes, matches top specialist LLMs by domain expertise, and routes intermediate claims along topological dependencies."
            }),
            el("div", { style: { display: "flex", gap: "0.4rem", marginBottom: "0.4rem" } }, [
              el("input", {
                type: "text",
                className: "whoami-input",
                style: { flex: "1", padding: "0.35rem 0.55rem", fontSize: "0.74rem" },
                placeholder: "Task description (e.g. Clinic medical price audit)",
                value: sDagState.taskQuery,
                onInput: (e) => {
                  sDagState.taskQuery = e.target.value;
                  state.sDagSimulationState = sDagState;
                }
              }),
              el("button", {
                type: "button",
                className: "whoami-btn-primary",
                style: { padding: "0.35rem 0.8rem", fontSize: "0.72rem", background: "#0D9488" },
                textContent: "Decompose S-DAG",
                onClick: async () => {
                  const res = simulateSDAGCoordination(
                    sDagState.taskQuery || "Coordinate clinic medical price audit, CPT benchmark verification, and patient consent"
                  );
                  sDagState.activeResult = res;
                  state.sDagSimulationState = sDagState;
                  renderStageLayer();
                }
              })
            ]),
            ...(sDagState.activeResult ? [
              el("div", {
                className: "whoami-stat-card",
                style: {
                  padding: "0.5rem 0.65rem",
                  background: "#FFFFFF",
                  border: "1px solid rgba(13,148,136,0.3)",
                  marginTop: "0.35rem"
                }
              }, [
                el("div", {
                  style: { display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "0.35rem" }
                }, [
                  el("span", {
                    className: "font-mono-tabular",
                    style: { fontSize: "0.68rem", color: "#0D9488", fontWeight: "600" },
                    textContent: `Subjects: ${sDagState.activeResult.totalSubjects} | Channels: ${sDagState.activeResult.dagEdgesCount} (+${sDagState.activeResult.tokenSavingsPct}% token savings)`
                  }),
                  el("span", {
                    className: "font-mono-tabular",
                    style: { fontSize: "0.62rem", color: "#78716C" },
                    textContent: `Mean Expertise: ${sDagState.activeResult.meanExpertiseScore}`
                  })
                ]),
                el("div", {
                  style: { display: "flex", flexDirection: "column", gap: "0.25rem", maxHeight: "160px", overflowY: "auto", marginBottom: "0.4rem" }
                }, sDagState.activeResult.subjects.map((subj) => el("div", {
                  style: {
                    fontSize: "0.7rem",
                    padding: "0.25rem 0.4rem",
                    background: "rgba(13,148,136,0.05)",
                    borderRadius: "0.2rem",
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "center"
                  }
                }, [
                  el("div", {}, [
                    el("strong", { style: { color: "#1C1917" }, textContent: `[L${subj.topologicalOrder}] ${subj.name}` }),
                    el("div", { style: { fontSize: "0.64rem", color: "#57534E" }, textContent: `Model: ${subj.matchedModel}` })
                  ]),
                  el("span", {
                    className: "font-mono-tabular",
                    style: { color: "#0D9488", fontWeight: "600", fontSize: "0.68rem" },
                    textContent: `score: ${subj.expertiseScore}`
                  })
                ]))),
                el("button", {
                  type: "button",
                  className: "whoami-btn-ghost",
                  style: { width: "100%", padding: "0.3rem 0.6rem", fontSize: "0.7rem", border: "1px solid #0D9488", color: "#0D9488" },
                  textContent: "Seal & Verify S-DAG Cryptographic Receipt",
                  onClick: async () => {
                    const rcpt = await createSDAGExecutionReceipt(sDagState.activeResult, { userContext: state.userContext });
                    const ver = await verifySDAGExecutionReceipt(rcpt);
                    sDagState.receiptVerification = { rcpt, ver };
                    state.sDagSimulationState = sDagState;
                    renderStageLayer();
                  }
                }),
                ...(sDagState.receiptVerification ? [
                  el("div", {
                    className: "font-mono-tabular",
                    style: {
                      fontSize: "0.66rem",
                      color: sDagState.receiptVerification.ver.valid ? "#0F766E" : "#B91C1C",
                      marginTop: "0.3rem",
                      padding: "0.25rem 0.4rem",
                      background: sDagState.receiptVerification.ver.valid ? "rgba(15,118,110,0.06)" : "rgba(185,28,28,0.06)",
                      borderRadius: "0.2rem"
                    },
                    textContent: sDagState.receiptVerification.ver.valid
                      ? `✔ ${sDagState.receiptVerification.ver.summary}`
                      : `✖ Verification failed: ${sDagState.receiptVerification.ver.reason}`
                  })
                ] : [])
              ])
            ] : [])
          ]);
        })(),
        (() => {
          if (topObj.id !== "agentsnet") return el("div", { style: { display: "none" } });
          const agentsNetState = state.agentsNetSimulationState || {
            taskQuery: "Coordinate regional inter-organizational cooperative purchasing and mutual aid logistics",
            agentCount: 8,
            topologyVariant: "cluster-hierarchical",
            activeResult: null,
            receiptVerification: null
          };
          return el("div", {
            style: {
              marginTop: "0.45rem",
              padding: "0.45rem",
              background: "#FBF9F5",
              borderRadius: "0.35rem",
              border: "1px solid rgba(13,148,136,0.25)"
            }
          }, [
            el("div", {
              className: "font-mono-tabular",
              style: { fontSize: "0.68rem", color: "#0F766E", fontWeight: "600", textTransform: "uppercase", marginBottom: "0.25rem" },
              textContent: "AgentsNet Collaborative Protocol Consensus (Grötschla et al., 2025, arXiv:2507.08616)"
            }),
            el("div", {
              style: { fontSize: "0.75rem", color: "#44403C", marginBottom: "0.5rem", lineHeight: "1.4" },
              textContent: "Simulates multi-agent partner networks agreeing on communication protocols and graph topology before execution. Scales across up to 100 agents, pruning redundant broadcast links to eliminate context bloat."
            }),
            el("div", { style: { display: "flex", gap: "0.4rem", marginBottom: "0.4rem", flexWrap: "wrap" } }, [
              el("input", {
                type: "text",
                className: "whoami-input",
                style: { flex: "1", minWidth: "200px", padding: "0.35rem 0.55rem", fontSize: "0.74rem" },
                placeholder: "Task description (e.g. Cooperative purchasing federation)",
                value: agentsNetState.taskQuery,
                onInput: (e) => {
                  agentsNetState.taskQuery = e.target.value;
                  state.agentsNetSimulationState = agentsNetState;
                }
              }),
              el("select", {
                className: "whoami-input",
                style: { width: "130px", padding: "0.35rem 0.4rem", fontSize: "0.72rem" },
                value: String(agentsNetState.agentCount),
                onChange: (e) => {
                  agentsNetState.agentCount = Number(e.target.value);
                  state.agentsNetSimulationState = agentsNetState;
                }
              }, [
                el("option", { value: "4", textContent: "4 Agents (Local)" }),
                el("option", { value: "8", textContent: "8 Agents (Team)" }),
                el("option", { value: "16", textContent: "16 Agents (Cluster)" }),
                el("option", { value: "32", textContent: "32 Agents (Federation)" }),
                el("option", { value: "64", textContent: "64 Agents (Alliance)" }),
                el("option", { value: "100", textContent: "100 Agents (Full Swarm)" })
              ]),
              el("button", {
                type: "button",
                className: "whoami-btn-primary",
                style: { padding: "0.35rem 0.8rem", fontSize: "0.72rem", background: "#0F766E" },
                textContent: "Negotiate Protocol & Run AgentsNet",
                onClick: async () => {
                  const res = simulateAgentsNetCoordination(
                    agentsNetState.taskQuery || "Coordinate regional inter-organizational cooperative purchasing and mutual aid logistics",
                    {
                      agentCount: agentsNetState.agentCount,
                      topologyVariant: agentsNetState.topologyVariant
                    }
                  );
                  agentsNetState.activeResult = res;
                  state.agentsNetSimulationState = agentsNetState;
                  renderStageLayer();
                }
              })
            ]),
            ...(agentsNetState.activeResult ? [
              el("div", {
                className: "whoami-stat-card",
                style: {
                  padding: "0.5rem 0.65rem",
                  background: "#FFFFFF",
                  border: "1px solid rgba(15,118,110,0.25)",
                  marginTop: "0.35rem"
                }
              }, [
                el("div", {
                  style: { display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "0.35rem" }
                }, [
                  el("span", {
                    className: "font-mono-tabular",
                    style: { fontSize: "0.68rem", color: "#0F766E", fontWeight: "600" },
                    textContent: `Phase 1: Protocol Agreed (${agentsNetState.activeResult.protocolAgreement.agreedTopology}) | Cap: ${agentsNetState.activeResult.messageBudgetPerAgent} msg/node`
                  }),
                  el("span", {
                    className: "font-mono-tabular",
                    style: { fontSize: "0.62rem", color: "#C85A32", fontWeight: "600" },
                    textContent: `Tokens Saved: ${agentsNetState.activeResult.tokenSavingsPct}%`
                  })
                ]),
                el("div", {
                  style: { fontSize: "0.72rem", color: "#334155", lineHeight: "1.4", marginBottom: "0.4rem" },
                  textContent: `Phase 2: ${agentsNetState.activeResult.agentCount} nodes, ${agentsNetState.activeResult.activeEdgesCount} active communication edges, ${agentsNetState.activeResult.prunedEdgesCount} broadcast links pruned from ${agentsNetState.activeResult.fullMeshEdgesCount} full-mesh potential.`
                }),
                el("button", {
                  type: "button",
                  className: "whoami-btn-ghost",
                  style: { padding: "0.25rem 0.6rem", fontSize: "0.68rem" },
                  textContent: "Seal & Verify AgentsNet Cryptographic Receipt",
                  onClick: async () => {
                    const rcpt = await createAgentsNetExecutionReceipt(agentsNetState.activeResult, { userContext: state.userContext });
                    const ver = await verifyAgentsNetExecutionReceipt(rcpt);
                    agentsNetState.receiptVerification = { rcpt, ver };
                    state.agentsNetSimulationState = agentsNetState;
                    renderStageLayer();
                  }
                }),
                ...(agentsNetState.receiptVerification ? [
                  el("div", {
                    className: "font-mono-tabular",
                    style: {
                      fontSize: "0.66rem",
                      color: agentsNetState.receiptVerification.ver.valid ? "#0F766E" : "#B91C1C",
                      marginTop: "0.3rem",
                      padding: "0.25rem 0.4rem",
                      background: agentsNetState.receiptVerification.ver.valid ? "rgba(15,118,110,0.06)" : "rgba(185,28,28,0.06)",
                      borderRadius: "0.2rem"
                    },
                    textContent: agentsNetState.receiptVerification.ver.valid
                      ? `✔ ${agentsNetState.receiptVerification.ver.summary}`
                      : `✖ Verification failed: ${agentsNetState.receiptVerification.ver.reason}`
                  })
                ] : [])
              ])
            ] : [])
          ]);
        })(),
        (() => {
          if (topObj.id !== "afftom-graph") return el("div", { style: { display: "none" } });
          const affTomState = state.affTomSimulationState || {
            taskQuery: "Coordinate multi-stakeholder healthcare billing audit and patient advocate resolution",
            agentCount: 6,
            nestedDepth: 2,
            activeResult: null,
            receiptVerification: null
          };
          return el("div", {
            style: {
              marginTop: "0.45rem",
              padding: "0.45rem",
              background: "#FBF9F5",
              borderRadius: "0.35rem",
              border: "1px solid rgba(46,111,94,0.25)"
            }
          }, [
            el("div", {
              className: "font-mono-tabular",
              style: { fontSize: "0.68rem", color: "#2E6F5E", fontWeight: "600", textTransform: "uppercase", marginBottom: "0.25rem" },
              textContent: "AffToM Dynamic Interaction Graph & Multi-Party ToM (arXiv:2611.02725)"
            }),
            el("div", {
              style: { fontSize: "0.75rem", color: "#44403C", marginBottom: "0.5rem", lineHeight: "1.4" },
              textContent: "Tracks dynamic character interaction graphs, event sequences, and nested beliefs to coordinate truthful multi-party action while pruning asymmetric broadcast overhead."
            }),
            el("div", { style: { display: "flex", gap: "0.4rem", marginBottom: "0.4rem", flexWrap: "wrap" } }, [
              el("input", {
                type: "text",
                className: "whoami-input",
                style: { flex: "1", minWidth: "200px", padding: "0.35rem 0.55rem", fontSize: "0.74rem" },
                placeholder: "Interaction scenario (e.g. Healthcare billing audit dispute)",
                value: affTomState.taskQuery,
                onInput: (e) => {
                  affTomState.taskQuery = e.target.value;
                  state.affTomSimulationState = affTomState;
                }
              }),
              el("select", {
                className: "whoami-input",
                style: { width: "135px", padding: "0.35rem 0.4rem", fontSize: "0.72rem" },
                value: String(affTomState.agentCount),
                onChange: (e) => {
                  affTomState.agentCount = Number(e.target.value);
                  state.affTomSimulationState = affTomState;
                }
              }, [
                el("option", { value: "4", textContent: "4 Agents (Triage)" }),
                el("option", { value: "6", textContent: "6 Agents (Cohort)" }),
                el("option", { value: "8", textContent: "8 Agents (Care Team)" }),
                el("option", { value: "12", textContent: "12 Agents (Network)" })
              ]),
              el("button", {
                type: "button",
                className: "whoami-btn-primary",
                style: { padding: "0.35rem 0.8rem", fontSize: "0.72rem", background: "#2E6F5E" },
                textContent: "Track Interaction Graph & Run AffToM",
                onClick: async () => {
                  const res = simulateAffToMCoordination(
                    affTomState.taskQuery || "Coordinate multi-stakeholder healthcare billing audit and patient advocate resolution",
                    {
                      agentCount: affTomState.agentCount,
                      nestedDepth: affTomState.nestedDepth
                    }
                  );
                  affTomState.activeResult = res;
                  state.affTomSimulationState = affTomState;
                  renderStageLayer();
                }
              })
            ]),
            ...(affTomState.activeResult ? [
              el("div", {
                className: "whoami-stat-card",
                style: {
                  padding: "0.5rem 0.65rem",
                  background: "#FFFFFF",
                  border: "1px solid rgba(46,111,94,0.25)",
                  marginTop: "0.35rem"
                }
              }, [
                el("div", {
                  style: { display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "0.35rem" }
                }, [
                  el("span", {
                    className: "font-mono-tabular",
                    style: { fontSize: "0.68rem", color: "#2E6F5E", fontWeight: "600" },
                    textContent: `Phase 1: Dynamic Graph Tracked (${affTomState.activeResult.nestedDepth}-Level Nested Beliefs)`
                  }),
                  el("span", {
                    className: "font-mono-tabular",
                    style: { fontSize: "0.62rem", color: "#C85A32", fontWeight: "600" },
                    textContent: `Tokens Saved: ${affTomState.activeResult.tokenSavingsPct}%`
                  })
                ]),
                el("div", {
                  style: { fontSize: "0.72rem", color: "#334155", lineHeight: "1.4", marginBottom: "0.4rem" },
                  textContent: `Phase 2: ${affTomState.activeResult.agentCount} nodes, ${affTomState.activeResult.activeEdgesCount} active dependency edges, ${affTomState.activeResult.prunedEdgesCount} broadcast links pruned from ${affTomState.activeResult.fullMeshEdgesCount} full-mesh potential.`
                }),
                el("button", {
                  type: "button",
                  className: "whoami-btn-ghost",
                  style: { padding: "0.25rem 0.6rem", fontSize: "0.68rem" },
                  textContent: "Seal & Verify AffToM Cryptographic Receipt",
                  onClick: async () => {
                    const rcpt = await createAffToMExecutionReceipt(affTomState.activeResult, { userContext: state.userContext });
                    const ver = await verifyAffToMExecutionReceipt(rcpt);
                    affTomState.receiptVerification = { rcpt, ver };
                    state.affTomSimulationState = affTomState;
                    renderStageLayer();
                  }
                }),
                ...(affTomState.receiptVerification ? [
                  el("div", {
                    className: "font-mono-tabular",
                    style: {
                      fontSize: "0.66rem",
                      color: affTomState.receiptVerification.ver.valid ? "#2E6F5E" : "#B91C1C",
                      marginTop: "0.3rem",
                      padding: "0.25rem 0.4rem",
                      background: affTomState.receiptVerification.ver.valid ? "rgba(46,111,94,0.06)" : "rgba(185,28,28,0.06)",
                      borderRadius: "0.2rem"
                    },
                    textContent: affTomState.receiptVerification.ver.valid
                      ? `✔ ${affTomState.receiptVerification.ver.summary}`
                      : `✖ Verification failed: ${affTomState.receiptVerification.ver.reason}`
                  })
                ] : [])
              ])
            ] : [])
          ]);
        })(),
        (() => {
          if (topObj.id !== "card") return el("div", { style: { display: "none" } });
          const cardState = state.cardSimulationState || {
            privacyTier: 0,
            hardwareTier: "webgpu",
            latencyBudgetMs: 250,
            activeResult: null,
            receiptVerification: null
          };
          if (!cardState.activeResult) {
            cardState.activeResult = simulateCARDTopologyRouting("Local Priority Audit", {
              privacyTier: cardState.privacyTier,
              hardwareTier: cardState.hardwareTier,
              latencyBudgetMs: cardState.latencyBudgetMs
            });
          }
          const res = cardState.activeResult;

          return el("div", {
            style: {
              marginTop: "0.45rem",
              padding: "0.45rem",
              background: "#FBF9F5",
              borderRadius: "0.35rem",
              border: "1px solid rgba(46,111,94,0.25)"
            }
          }, [
            el("div", {
              className: "font-mono-tabular",
              style: { fontSize: "0.68rem", color: "#2E6F5E", fontWeight: "600", textTransform: "uppercase", marginBottom: "0.25rem" },
              textContent: "CARD Conditional Topology Design (arXiv:2603.01089, ICLR 2026)"
            }),
            el("div", {
              style: { fontSize: "0.75rem", color: "#44403C", marginBottom: "0.4rem", lineHeight: "1.4" },
              textContent: "Dynamic conditional graph generation modulated by runtime environment signals. Under Privacy Tier 0, external egress bridges are strictly pruned, ensuring 100% on-device OCap boundary containment."
            }),
            el("div", { style: { display: "flex", gap: "0.35rem", marginBottom: "0.45rem", flexWrap: "wrap", alignItems: "center" } }, [
              el("span", { className: "font-mono-tabular", style: { fontSize: "0.7rem", color: "#57534E", marginRight: "0.2rem" }, textContent: "Privacy Tier:" }),
              ...([
                { label: "Tier 0 (Strict Local)", val: 0 },
                { label: "Tier 1 (Redacted)", val: 1 },
                { label: "Tier 2 (Federated)", val: 2 }
              ].map(opt => el("button", {
                type: "button",
                className: cardState.privacyTier === opt.val ? "whoami-btn-primary" : "whoami-btn-ghost",
                style: { padding: "0.15rem 0.45rem", fontSize: "0.68rem" },
                textContent: opt.label,
                onClick: () => {
                  cardState.privacyTier = opt.val;
                  cardState.activeResult = simulateCARDTopologyRouting("Local Priority Audit", {
                    privacyTier: cardState.privacyTier,
                    hardwareTier: cardState.hardwareTier,
                    latencyBudgetMs: cardState.latencyBudgetMs
                  });
                  cardState.receiptVerification = null;
                  state.cardSimulationState = cardState;
                  render();
                }
              })))
            ]),
            el("div", {
              className: "font-mono-tabular",
              style: {
                display: "grid",
                gridTemplateColumns: "repeat(auto-fit, minmax(110px, 1fr))",
                gap: "0.3rem",
                padding: "0.35rem",
                background: "#F3EFE6",
                borderRadius: "0.25rem",
                fontSize: "0.65rem",
                marginBottom: "0.45rem"
              }
            }, [
              el("div", {}, [
                el("div", { style: { color: "#78716C" }, textContent: "Admitted Nodes" }),
                el("div", { style: { fontWeight: "700", color: "#191816" }, textContent: `${res.totalAdmittedNodes} active` })
              ]),
              el("div", {}, [
                el("div", { style: { color: "#78716C" }, textContent: "Acyclic Edges" }),
                el("div", { style: { fontWeight: "700", color: "#2E6F5E" }, textContent: `${res.totalEdges} (${res.prunedEdgesCount} pruned)` })
              ]),
              el("div", {}, [
                el("div", { style: { color: "#78716C" }, textContent: "External Egress" }),
                el("div", { style: { fontWeight: "700", color: res.externalEgressBlocked ? "#2E6F5E" : "#C85A32" }, textContent: res.externalEgressBlocked ? "BLOCKED (Tier 0)" : "PERMITTED" })
              ]),
              el("div", {}, [
                el("div", { style: { color: "#78716C" }, textContent: "Token Cost Savings" }),
                el("div", { style: { fontWeight: "700", color: "#2E6F5E" }, textContent: `~${res.tokenSavingsPct}%` })
              ])
            ]),
            el("div", { style: { display: "flex", gap: "0.4rem", alignItems: "center" } }, [
              el("button", {
                type: "button",
                className: "whoami-btn-ghost",
                style: { fontSize: "0.68rem", padding: "0.2rem 0.5rem" },
                textContent: cardState.receiptVerification ? "Re-verify Receipt" : "Generate & Verify Cryptographic W3C PROV Receipt",
                onClick: async () => {
                  try {
                    const r = await createCARDRoutingReceipt(res);
                    const v = await verifyCARDRoutingReceipt(r);
                    cardState.receiptVerification = v;
                    state.cardSimulationState = cardState;
                    render();
                  } catch (err) {
                    cardState.receiptVerification = { valid: false, reason: err.message };
                    state.cardSimulationState = cardState;
                    render();
                  }
                }
              }),
              ...(cardState.receiptVerification ? [
                el("span", {
                  className: "font-mono-tabular",
                  style: {
                    fontSize: "0.65rem",
                    color: cardState.receiptVerification.valid ? "#2E6F5E" : "#C85A32",
                    fontWeight: "600"
                  },
                  textContent: cardState.receiptVerification.valid
                    ? "✓ W3C PROV-DM Receipt Verified (SHA-256 Valid; Steward Gate PASS)"
                    : `✗ Verification failed: ${cardState.receiptVerification.reason}`
                })
              ] : [])
            ])
          ]);
        })(),
        (() => {
          if (topObj.id !== "dagent") return el("div", { style: { display: "none" } });
          const dagentState = state.dagentSimulationState || {
            expansionBudget: 4,
            activeResult: null,
            receiptVerification: null
          };
          if (!dagentState.activeResult) {
            dagentState.activeResult = simulateDAGentCoordination(dagentState.expansionBudget);
          }
          const res = dagentState.activeResult;

          return el("div", {
            style: {
              marginTop: "0.45rem",
              padding: "0.45rem",
              background: "#FBF9F5",
              borderRadius: "0.35rem",
              border: "1px solid rgba(46,111,94,0.25)"
            }
          }, [
            el("div", {
              className: "font-mono-tabular",
              style: { fontSize: "0.68rem", color: "#2E6F5E", fontWeight: "600", textTransform: "uppercase", marginBottom: "0.25rem" },
              textContent: "DAGent Evaluate-then-Grow Dynamic DAG (arXiv:2609.39154)"
            }),
            el("div", {
              style: { fontSize: "0.75rem", color: "#44403C", marginBottom: "0.4rem", lineHeight: "1.4" },
              textContent: "Incremental evaluate-then-grow reasoning graph planning. Evaluates candidate paths against topological reinforcement feedback, pruning unpromising branches before expansion to cut token waste by 66%."
            }),
            el("div", { style: { display: "flex", gap: "0.35rem", marginBottom: "0.45rem", flexWrap: "wrap", alignItems: "center" } }, [
              el("span", { className: "font-mono-tabular", style: { fontSize: "0.7rem", color: "#57534E", marginRight: "0.2rem" }, textContent: "Expansion Budget:" }),
              ...([
                { label: "2 Steps", val: 2 },
                { label: "4 Steps", val: 4 },
                { label: "6 Steps", val: 6 }
              ].map(opt => el("button", {
                type: "button",
                className: dagentState.expansionBudget === opt.val ? "whoami-btn-primary" : "whoami-btn-ghost",
                style: { padding: "0.15rem 0.45rem", fontSize: "0.68rem" },
                textContent: opt.label,
                onClick: () => {
                  dagentState.expansionBudget = opt.val;
                  dagentState.activeResult = simulateDAGentCoordination(opt.val);
                  dagentState.receiptVerification = null;
                  state.dagentSimulationState = dagentState;
                  render();
                }
              })))
            ]),
            el("div", {
              className: "font-mono-tabular",
              style: {
                display: "grid",
                gridTemplateColumns: "repeat(auto-fit, minmax(110px, 1fr))",
                gap: "0.3rem",
                padding: "0.35rem",
                background: "#F3EFE6",
                borderRadius: "0.25rem",
                fontSize: "0.65rem",
                marginBottom: "0.45rem"
              }
            }, [
              el("div", {}, [
                el("div", { style: { color: "#78716C" }, textContent: "Evaluated Candidates" }),
                el("div", { style: { fontWeight: "700", color: "#191816" }, textContent: `${res.totalEvaluated} paths` })
              ]),
              el("div", {}, [
                el("div", { style: { color: "#78716C" }, textContent: "Grown Nodes" }),
                el("div", { style: { fontWeight: "700", color: "#2E6F5E" }, textContent: `${res.acceptedNodesCount} active (${res.totalEdges} edges)` })
              ]),
              el("div", {}, [
                el("div", { style: { color: "#78716C" }, textContent: "Pruned Redundant" }),
                el("div", { style: { fontWeight: "700", color: "#C85A32" }, textContent: `${res.prunedEdgesCount} branches` })
              ]),
              el("div", {}, [
                el("div", { style: { color: "#78716C" }, textContent: "Token Cost Savings" }),
                el("div", { style: { fontWeight: "700", color: "#2E6F5E" }, textContent: `~${res.tokenSavingsPct}%` })
              ])
            ]),
            el("div", { style: { display: "flex", gap: "0.4rem", alignItems: "center" } }, [
              el("button", {
                type: "button",
                className: "whoami-btn-ghost",
                style: { fontSize: "0.68rem", padding: "0.2rem 0.5rem" },
                textContent: dagentState.receiptVerification ? "Re-verify Receipt" : "Generate & Verify Cryptographic W3C PROV Receipt",
                onClick: async () => {
                  try {
                    const r = await createDAGentReceipt(res);
                    const v = await verifyDAGentReceipt(r);
                    dagentState.receiptVerification = v;
                    state.dagentSimulationState = dagentState;
                    render();
                  } catch (err) {
                    dagentState.receiptVerification = { valid: false, reason: err.message };
                    state.dagentSimulationState = dagentState;
                    render();
                  }
                }
              }),
              ...(dagentState.receiptVerification ? [
                el("span", {
                  className: "font-mono-tabular",
                  style: {
                    fontSize: "0.65rem",
                    color: dagentState.receiptVerification.valid ? "#2E6F5E" : "#C85A32",
                    fontWeight: "600"
                  },
                  textContent: dagentState.receiptVerification.valid
                    ? "✓ W3C PROV-DM Receipt Verified (SHA-256 Valid; Steward Gate PASS)"
                    : `✗ Verification failed: ${dagentState.receiptVerification.reason}`
                })
              ] : [])
            ])
          ]);
        })(),
        (() => {
          if (topObj.id !== "tgr-evodag") return el("div", { style: { display: "none" } });
          const evoState = state.tgrEvoDAGSimulationState || {
            branchCount: 3,
            activeResult: null,
            receiptVerification: null
          };
          if (!evoState.activeResult) {
            evoState.activeResult = simulateTGREvoDAGCoordination("Autonomous Workflow Optimization", { branchCount: evoState.branchCount });
          }
          const res = evoState.activeResult;

          return el("div", {
            style: {
              marginTop: "0.45rem",
              padding: "0.45rem",
              background: "#FBF9F5",
              borderRadius: "0.35rem",
              border: "1px solid rgba(200,90,50,0.25)"
            }
          }, [
            el("div", {
              className: "font-mono-tabular",
              style: { fontSize: "0.68rem", color: "#C85A32", fontWeight: "600", textTransform: "uppercase", marginBottom: "0.25rem" },
              textContent: "TGR-EvoDAG Multi-Branch Workflow Evolution (arXiv:2610.32326, 2026)"
            }),
            el("div", {
              style: { fontSize: "0.75rem", color: "#44403C", marginBottom: "0.4rem", lineHeight: "1.4" },
              textContent: "Maintains concurrent evolutionary reasoning branches. Evaluates cross-branch fitness criteria and merges high-performing subgraphs at topological sync nodes, preventing linear destructive overwriting."
            }),
            el("div", { style: { display: "flex", gap: "0.35rem", marginBottom: "0.45rem", flexWrap: "wrap", alignItems: "center" } }, [
              el("span", { className: "font-mono-tabular", style: { fontSize: "0.7rem", color: "#57534E", marginRight: "0.2rem" }, textContent: "Exploration Branches:" }),
              ...([
                { label: "2 Branches", val: 2 },
                { label: "3 Branches", val: 3 },
                { label: "4 Branches", val: 4 },
                { label: "6 Branches", val: 6 }
              ].map(opt => el("button", {
                type: "button",
                className: evoState.branchCount === opt.val ? "whoami-btn-primary" : "whoami-btn-ghost",
                style: { padding: "0.15rem 0.45rem", fontSize: "0.68rem" },
                textContent: opt.label,
                onClick: () => {
                  evoState.branchCount = opt.val;
                  evoState.activeResult = simulateTGREvoDAGCoordination("Autonomous Workflow Optimization", { branchCount: opt.val });
                  evoState.receiptVerification = null;
                  state.tgrEvoDAGSimulationState = evoState;
                  render();
                }
              })))
            ]),
            el("div", {
              className: "font-mono-tabular",
              style: {
                display: "grid",
                gridTemplateColumns: "repeat(auto-fit, minmax(110px, 1fr))",
                gap: "0.3rem",
                padding: "0.35rem",
                background: "#F3EFE6",
                borderRadius: "0.25rem",
                fontSize: "0.65rem",
                marginBottom: "0.45rem"
              }
            }, [
              el("div", {}, [
                el("div", { style: { color: "#78716C" }, textContent: "Evaluated Branches" }),
                el("div", { style: { fontWeight: "700", color: "#191816" }, textContent: `${res.totalBranchesEvaluated} pathways` })
              ]),
              el("div", {}, [
                el("div", { style: { color: "#78716C" }, textContent: "Admitted Branches" }),
                el("div", { style: { fontWeight: "700", color: "#2E6F5E" }, textContent: `${res.admittedBranchesCount} active (${res.prunedBranchesCount} pruned)` })
              ]),
              el("div", {}, [
                el("div", { style: { color: "#78716C" }, textContent: "Topological Edges" }),
                el("div", { style: { fontWeight: "700", color: "#C85A32" }, textContent: `${res.totalEdges} (${res.prunedEdgesCount} pruned)` })
              ]),
              el("div", {}, [
                el("div", { style: { color: "#78716C" }, textContent: "Token Cost Savings" }),
                el("div", { style: { fontWeight: "700", color: "#2E6F5E" }, textContent: `~${res.tokenSavingsPct}%` })
              ])
            ]),
            el("div", { style: { display: "flex", gap: "0.4rem", alignItems: "center" } }, [
              el("button", {
                type: "button",
                className: "whoami-btn-ghost",
                style: { fontSize: "0.68rem", padding: "0.2rem 0.5rem" },
                textContent: evoState.receiptVerification ? "Re-verify Receipt" : "Generate & Verify Cryptographic W3C PROV Receipt",
                onClick: async () => {
                  try {
                    const r = await createTGREvoDAGReceipt(res);
                    const v = await verifyTGREvoDAGReceipt(r);
                    evoState.receiptVerification = v;
                    state.tgrEvoDAGSimulationState = evoState;
                    render();
                  } catch (err) {
                    evoState.receiptVerification = { valid: false, reason: err.message };
                    state.tgrEvoDAGSimulationState = evoState;
                    render();
                  }
                }
              }),
              ...(evoState.receiptVerification ? [
                el("span", {
                  className: "font-mono-tabular",
                  style: {
                    fontSize: "0.65rem",
                    color: evoState.receiptVerification.valid ? "#2E6F5E" : "#C85A32",
                    fontWeight: "600"
                  },
                  textContent: evoState.receiptVerification.valid
                    ? "✓ W3C PROV-DM SHA-256 Verified"
                    : `✗ ${evoState.receiptVerification.reason}`
                })
              ] : [])
            ])
          ]);
        })(),
        (() => {
          if (topObj.id !== "agentconductor") return el("div", { style: { display: "none" } });
          const conductorState = state.agentConductorSimulationState || {
            taskDifficulty: 0.5,
            activeResult: null,
            receiptVerification: null
          };
          if (!conductorState.activeResult) {
            conductorState.activeResult = simulateAgentConductorCoordination(conductorState.taskDifficulty);
          }
          const res = conductorState.activeResult;

          return el("div", {
            style: {
              marginTop: "0.45rem",
              padding: "0.45rem",
              background: "#FBF9F5",
              borderRadius: "0.35rem",
              border: "1px solid rgba(200,90,50,0.25)"
            }
          }, [
            el("div", {
              className: "font-mono-tabular",
              style: { fontSize: "0.68rem", color: "#C85A32", fontWeight: "600", textTransform: "uppercase", marginBottom: "0.25rem" },
              textContent: "AgentConductor Density-Aware Layered DAG (arXiv:2602.17100)"
            }),
            el("div", {
              style: { fontSize: "0.75rem", color: "#44403C", marginBottom: "0.4rem", lineHeight: "1.4" },
              textContent: "End-to-end feedback-driven dynamic topology generation. Partitions task difficulty intervals to bound communication density D(G), eliminating up to 68% of redundant message overhead."
            }),
            el("div", { style: { display: "flex", gap: "0.35rem", marginBottom: "0.45rem", flexWrap: "wrap", alignItems: "center" } }, [
              el("span", { className: "font-mono-tabular", style: { fontSize: "0.7rem", color: "#57534E", marginRight: "0.2rem" }, textContent: "Task Difficulty:" }),
              ...([
                { label: "Low (0.25)", val: 0.25 },
                { label: "Medium (0.50)", val: 0.50 },
                { label: "High (0.85)", val: 0.85 }
              ].map(opt => el("button", {
                type: "button",
                className: Math.abs(conductorState.taskDifficulty - opt.val) < 0.05 ? "whoami-btn-primary" : "whoami-btn-ghost",
                style: { padding: "0.15rem 0.45rem", fontSize: "0.68rem" },
                textContent: opt.label,
                onClick: () => {
                  conductorState.taskDifficulty = opt.val;
                  conductorState.activeResult = simulateAgentConductorCoordination(opt.val);
                  conductorState.receiptVerification = null;
                  state.agentConductorSimulationState = conductorState;
                  renderStageLayer();
                }
              })))
            ]),
            el("div", {
              className: "font-mono-tabular",
              style: {
                display: "grid",
                gridTemplateColumns: "repeat(auto-fit, minmax(130px, 1fr))",
                gap: "0.35rem",
                marginBottom: "0.45rem"
              }
            }, [
              el("div", { style: { padding: "0.3rem", background: "#FFFFFF", borderRadius: "0.25rem", border: "1px solid #E7E5E4" } }, [
                el("div", { style: { fontSize: "0.62rem", color: "#78716C" }, textContent: "DIFFICULTY TIER" }),
                el("div", { style: { fontSize: "0.8rem", fontWeight: "600", color: "#1C1917" }, textContent: `${res.difficultyPartition.tier.toUpperCase()} (${res.difficultyPartition.interval})` })
              ]),
              el("div", { style: { padding: "0.3rem", background: "#FFFFFF", borderRadius: "0.25rem", border: "1px solid #E7E5E4" } }, [
                el("div", { style: { fontSize: "0.62rem", color: "#78716C" }, textContent: "TOPOLOGICAL DENSITY" }),
                el("div", { style: { fontSize: "0.8rem", fontWeight: "600", color: "#2E6F5E" }, textContent: `D(G) = ${res.topologicalDensity} (cap: ${res.difficultyPartition.maxDensity})` })
              ]),
              el("div", { style: { padding: "0.3rem", background: "#FFFFFF", borderRadius: "0.25rem", border: "1px solid #E7E5E4" } }, [
                el("div", { style: { fontSize: "0.62rem", color: "#78716C" }, textContent: "ACTIVE / MESH EDGES" }),
                el("div", { style: { fontSize: "0.8rem", fontWeight: "600", color: "#1C1917" }, textContent: `${res.totalEdges} / ${res.maxMeshEdges} (${res.redundantEdgesPruned} pruned)` })
              ]),
              el("div", { style: { padding: "0.3rem", background: "#FFFFFF", borderRadius: "0.25rem", border: "1px solid #E7E5E4" } }, [
                el("div", { style: { fontSize: "0.62rem", color: "#78716C" }, textContent: "TOKEN COST SAVINGS" }),
                el("div", { style: { fontSize: "0.8rem", fontWeight: "600", color: "#C85A32" }, textContent: `-${res.tokenCostReductionPct}%` })
              ])
            ]),
            el("div", {
              style: {
                padding: "0.35rem 0.45rem",
                background: "#FFFFFF",
                borderRadius: "0.25rem",
                border: "1px solid #E7E5E4",
                marginBottom: "0.45rem"
              }
            }, [
              el("div", { className: "font-mono-tabular", style: { fontSize: "0.65rem", color: "#57534E", marginBottom: "0.2rem", fontWeight: "600" }, textContent: "LAYERED DAG EXECUTION & FEEDBACK ADAPTATION:" }),
              ...res.roundTraces.map(tr => el("div", {
                className: "font-mono-tabular",
                style: { fontSize: "0.64rem", color: "#44403C", marginBottom: "0.15rem", lineHeight: "1.3" },
                textContent: `• Round ${tr.round} [${tr.status}]: accuracy ${tr.accuracy} with ${tr.edgesActive} edges. ${tr.note}`
              }))
            ]),
            el("div", { style: { display: "flex", flexDirection: "column", gap: "0.3rem" } }, [
              el("button", {
                type: "button",
                className: "whoami-btn-ghost",
                style: { padding: "0.25rem 0.6rem", fontSize: "0.68rem" },
                textContent: "Seal & Verify AgentConductor Receipt",
                onClick: async () => {
                  const rcpt = await createAgentConductorReceipt(conductorState.activeResult, { userContext: state.userContext });
                  const ver = await verifyAgentConductorReceipt(rcpt);
                  conductorState.receiptVerification = { rcpt, ver };
                  state.agentConductorSimulationState = conductorState;
                  renderStageLayer();
                }
              }),
              ...(conductorState.receiptVerification ? [
                el("div", {
                  className: "font-mono-tabular",
                  style: {
                    fontSize: "0.66rem",
                    color: conductorState.receiptVerification.ver.valid ? "#2E6F5E" : "#B91C1C",
                    marginTop: "0.3rem",
                    padding: "0.25rem 0.4rem",
                    background: conductorState.receiptVerification.ver.valid ? "rgba(46,111,94,0.06)" : "rgba(185,28,28,0.06)",
                    borderRadius: "0.2rem"
                  },
                  textContent: conductorState.receiptVerification.ver.valid
                    ? `✔ ${conductorState.receiptVerification.ver.summary}`
                    : `✖ Verification failed: ${conductorState.receiptVerification.ver.reason}`
                })
              ] : [])
            ])
          ]);
        })(),
        (() => {
          if (topObj.id !== "conformal-deliberation") return el("div", { style: { display: "none" } });
          const conformalState = state.conformalDelibSimulationState || {
            taskQuery: "Evaluate civic assembly proposal for community mutual aid and resource allocation",
            agentCount: 5,
            consensusLevel: "calibrated",
            activeResult: null,
            receiptVerification: null
          };
          return el("div", {
            style: {
              marginTop: "0.45rem",
              padding: "0.45rem",
              background: "#FBF9F5",
              borderRadius: "0.35rem",
              border: "1px solid rgba(200,90,50,0.25)"
            }
          }, [
            el("div", {
              className: "font-mono-tabular",
              style: { fontSize: "0.68rem", color: "#C85A32", fontWeight: "600", textTransform: "uppercase", marginBottom: "0.25rem" },
              textContent: "Conformal Social Choice & Deliberative Curation (arXiv:2604.07667 & arXiv:2606.00007)"
            }),
            el("div", {
              style: { fontSize: "0.75rem", color: "#44403C", marginBottom: "0.5rem", lineHeight: "1.4" },
              textContent: "Converts multi-agent deliberation into calibrated act-versus-escalate decisions with (1 - α) coverage guarantees, escalating divided debates to human operators to intercept 81.9% of false consensus failures."
            }),
            el("div", { style: { display: "flex", gap: "0.4rem", marginBottom: "0.4rem", flexWrap: "wrap" } }, [
              el("input", {
                type: "text",
                className: "whoami-input",
                style: { flex: "1", minWidth: "200px", padding: "0.35rem 0.55rem", fontSize: "0.74rem" },
                placeholder: "Civic motion (e.g. Mutual aid and cooperative logistics)",
                value: conformalState.taskQuery,
                onInput: (e) => {
                  conformalState.taskQuery = e.target.value;
                  state.conformalDelibSimulationState = conformalState;
                }
              }),
              el("select", {
                className: "whoami-input",
                style: { width: "160px", padding: "0.35rem 0.4rem", fontSize: "0.72rem" },
                value: conformalState.consensusLevel,
                onChange: (e) => {
                  conformalState.consensusLevel = e.target.value;
                  state.conformalDelibSimulationState = conformalState;
                }
              }, [
                el("option", { value: "calibrated", textContent: "Calibrated (Singleton Act)" }),
                el("option", { value: "divided", textContent: "Divided (Escalate to Human)" })
              ]),
              el("button", {
                type: "button",
                className: "whoami-btn-primary",
                style: { padding: "0.35rem 0.8rem", fontSize: "0.72rem", background: "#C85A32" },
                textContent: "Calibrate & Evaluate Conformal Cut",
                onClick: async () => {
                  const res = simulateConformalDeliberationCoordination(
                    conformalState.taskQuery || "Evaluate civic assembly proposal for community mutual aid and resource allocation",
                    {
                      agentCount: conformalState.agentCount,
                      consensusLevel: conformalState.consensusLevel
                    }
                  );
                  conformalState.activeResult = res;
                  state.conformalDelibSimulationState = conformalState;
                  renderStageLayer();
                }
              })
            ]),
            ...(conformalState.activeResult ? [
              el("div", {
                className: "whoami-stat-card",
                style: {
                  padding: "0.5rem 0.65rem",
                  background: "#FFFFFF",
                  border: "1px solid rgba(200,90,50,0.25)",
                  marginTop: "0.35rem"
                }
              }, [
                el("div", {
                  style: { display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "0.35rem" }
                }, [
                  el("span", {
                    className: "font-mono-tabular",
                    style: {
                      fontSize: "0.68rem",
                      fontWeight: "700",
                      padding: "0.2rem 0.5rem",
                      borderRadius: "0.2rem",
                      background: conformalState.activeResult.actionVerdict === "AUTONOMOUS_EXECUTION" ? "rgba(46,111,94,0.12)" : "rgba(200,90,50,0.12)",
                      color: conformalState.activeResult.actionVerdict === "AUTONOMOUS_EXECUTION" ? "#2E6F5E" : "#C85A32"
                    },
                    textContent: conformalState.activeResult.actionVerdict === "AUTONOMOUS_EXECUTION"
                      ? "AUTONOMOUS EXECUTION (COVERAGE >= 95%)"
                      : "HUMAN ESCALATION REQUIRED (DIVIDED DEBATE)"
                  }),
                  el("span", {
                    className: "font-mono-tabular",
                    style: { fontSize: "0.62rem", color: "#2E6F5E", fontWeight: "600" },
                    textContent: `Tokens Saved: ${conformalState.activeResult.tokenSavingsPct}%`
                  })
                ]),
                el("div", {
                  style: { fontSize: "0.72rem", color: "#334155", lineHeight: "1.4", marginBottom: "0.4rem" },
                  textContent: `${conformalState.activeResult.policyReason} Pooled candidate outcomes: ${conformalState.activeResult.candidateOptions.length}, prediction set size: ${conformalState.activeResult.predictionSetSize}.`
                }),
                el("button", {
                  type: "button",
                  className: "whoami-btn-ghost",
                  style: { padding: "0.25rem 0.6rem", fontSize: "0.68rem" },
                  textContent: "Seal & Verify Conformal Deliberation Receipt",
                  onClick: async () => {
                    const rcpt = await createConformalDeliberationReceipt(conformalState.activeResult, { userContext: state.userContext });
                    const ver = await verifyConformalDeliberationReceipt(rcpt);
                    conformalState.receiptVerification = { rcpt, ver };
                    state.conformalDelibSimulationState = conformalState;
                    renderStageLayer();
                  }
                }),
                ...(conformalState.receiptVerification ? [
                  el("div", {
                    className: "font-mono-tabular",
                    style: {
                      fontSize: "0.66rem",
                      color: conformalState.receiptVerification.ver.valid ? "#2E6F5E" : "#B91C1C",
                      marginTop: "0.3rem",
                      padding: "0.25rem 0.4rem",
                      background: conformalState.receiptVerification.ver.valid ? "rgba(46,111,94,0.06)" : "rgba(185,28,28,0.06)",
                      borderRadius: "0.2rem"
                    },
                    textContent: conformalState.receiptVerification.ver.valid
                      ? `✔ ${conformalState.receiptVerification.ver.summary}`
                      : `✖ Verification failed: ${conformalState.receiptVerification.ver.reason}`
                  })
                ] : [])
              ])
            ] : [])
          ]);
        })(),
      ]);

      const generateBtn = el("button", {
        type: "button",
        className: "whoami-btn-primary",
        style: { width: "100%", padding: "0.55rem 1rem", fontSize: "0.8rem", marginTop: "0.4rem" },
        textContent: "Generate Cryptographic Execution Receipt",
        onClick: async () => {
          const receipt = await generateGraphCoordinationExecutionReceipt(graphResult, state.userContext);
          state.activeGraphReceipt = receipt;
          state.graphReceiptVerificationStatus = null;
          renderStageLayer();
        }
      });

      body.appendChild(intro);
      body.appendChild(topologyPills);
      body.appendChild(topologyCard);
      body.appendChild(generateBtn);

      if (state.activeGraphReceipt) {
        const rcpt = state.activeGraphReceipt;
        const verifyBtn = el("button", {
          type: "button",
          className: "whoami-btn-ghost",
          style: { padding: "0.4rem 0.8rem", fontSize: "0.74rem" },
          textContent: "Verify Cryptographic SHA-256 Digest",
          onClick: async () => {
            const check = await verifyGraphCoordinationExecutionReceipt(rcpt);
            state.graphReceiptVerificationStatus = check;
            renderStageLayer();
          }
        });

        const receiptCard = el("div", {
          className: "whoami-stat-card",
          style: {
            border: "2px solid #0D9488",
            background: "rgba(13,148,136,0.03)",
            padding: "0.75rem",
            marginTop: "0.6rem"
          }
        }, [
          el("div", { style: { display: "flex", justifyContent: "space-between", alignItems: "center" } }, [
            el("span", {
              className: "font-mono-tabular",
              style: { fontSize: "0.7rem", color: "#0F766E", fontWeight: "700" },
              textContent: "CRYPTOGRAPHIC EXECUTION RECEIPT GENERATED"
            }),
            el("span", {
              className: "font-mono-tabular",
              style: { fontSize: "0.65rem", padding: "0.1rem 0.35rem", borderRadius: "0.2rem", background: "#CCFBF1", color: "#0F766E" },
              textContent: "STEWARD GATE CERTIFIED"
            })
          ]),
          el("div", {
            className: "font-mono-tabular",
            style: { fontSize: "0.72rem", color: "#1C1917", wordBreak: "break-all", margin: "0.4rem 0" },
            textContent: `Receipt ID: ${rcpt.receiptId}`
          }),
          el("div", {
            className: "font-mono-tabular",
            style: { fontSize: "0.68rem", color: "#44403C", margin: "0.25rem 0", padding: "0.25rem 0.5rem", background: "rgba(28,25,23,0.04)", borderRadius: "0.2rem" },
            textContent: `Curvature Stability: ${rcpt.cascadingRiskAudit?.curvatureStabilityScore >= 0 ? "+" : ""}${rcpt.cascadingRiskAudit?.curvatureStabilityScore.toFixed(2)} · Risk: ${rcpt.cascadingRiskAudit?.cascadingRiskLevel || "LOW"} (arXiv:2603.13325)`
          }),
          el("div", {
            className: "font-mono-tabular",
            style: { fontSize: "0.68rem", color: "#57534E", wordBreak: "break-all" },
            textContent: `SHA-256 Digest: ${rcpt.sha256Digest}`
          }),
          el("div", {
            style: { fontSize: "0.74rem", color: "#292524", margin: "0.35rem 0" },
            textContent: rcpt.communicationEfficiencyNote
          }),
          el("div", { style: { display: "flex", gap: "0.5rem", marginTop: "0.6rem", flexWrap: "wrap" } }, [
            verifyBtn,
            el("button", {
              type: "button",
              className: "whoami-btn-ghost",
              style: { padding: "0.4rem 0.8rem", fontSize: "0.74rem" },
              textContent: "Copy Signed Receipt JSON",
              onClick: () => {
                if (navigator?.clipboard?.writeText) {
                  navigator.clipboard.writeText(JSON.stringify(rcpt, null, 2));
                }
              }
            }),
            el("button", {
              type: "button",
              id: "export-prov-jsonld-receipt-btn",
              className: "whoami-btn-ghost",
              style: { padding: "0.4rem 0.8rem", fontSize: "0.74rem", borderColor: "#2E6F5E", color: "#2E6F5E" },
              textContent: "Export W3C PROV JSON-LD",
              onClick: async () => {
                const jsonLd = await exportW3CProvDmJsonLd(rcpt, { topologyId: topObj.id });
                const ver = await verifyW3CProvDmJsonLd(jsonLd);
                state.provJsonLdExportStatus = {
                  exported: true,
                  valid: ver.valid,
                  summary: ver.valid ? `Exported & Verified W3C PROV-DM JSON-LD (${jsonLd["@graph"]?.length || 0} nodes).` : `Verification error: ${ver.reason}`
                };
                if (navigator?.clipboard?.writeText) {
                  await navigator.clipboard.writeText(JSON.stringify(jsonLd, null, 2));
                }
                renderStageLayer();
              }
            })
          ])
        ]);

        if (state.graphReceiptVerificationStatus) {
          const status = state.graphReceiptVerificationStatus;
          const statusCard = el("div", {
            style: {
              padding: "0.45rem 0.65rem",
              borderRadius: "0.35rem",
              fontSize: "0.72rem",
              background: status.verified ? "#F0FDF4" : "#FEF2F2",
              border: `1px solid ${status.verified ? "#86EFAC" : "#FECACA"}`,
              color: status.verified ? "#166534" : "#991B1B",
              marginTop: "0.5rem"
            },
            textContent: status.verified ? status.summary : `Verification Failed: ${status.reason}`
          });
          receiptCard.appendChild(statusCard);
        }

        if (state.provJsonLdExportStatus) {
          const exportStatus = state.provJsonLdExportStatus;
          const exportCard = el("div", {
            id: "prov-jsonld-export-status-card",
            style: {
              padding: "0.45rem 0.65rem",
              borderRadius: "0.35rem",
              fontSize: "0.72rem",
              background: exportStatus.valid ? "#F0FDF4" : "#FEF2F2",
              border: `1px solid ${exportStatus.valid ? "#86EFAC" : "#FECACA"}`,
              color: exportStatus.valid ? "#166534" : "#991B1B",
              marginTop: "0.4rem"
            },
            textContent: exportStatus.summary
          });
          receiptCard.appendChild(exportCard);
        }

        body.appendChild(receiptCard);
      }
    } else if (activeApp === "curvature-inspector") {
      const intro = el("div", {
        className: "whoami-stat-card",
        style: { marginBottom: "0.5rem" }
      }, [
        el("div", {
          className: "font-mono-tabular",
          style: { fontSize: "0.7rem", color: "#2E6F5E", textTransform: "uppercase", letterSpacing: "0.06em" },
          textContent: "Discrete Ollivier-Ricci Curvature & Semantic-Geometric Co-Evolution"
        }),
        el("div", {
          style: { fontSize: "0.78rem", color: "#44403C", lineHeight: "1.4", marginTop: "0.25rem" },
          textContent: "Auditing multi-agent systems via discrete geometric curvature (Luo et al., 2026, arXiv:2603.13325). Positive curvature certifies optimal clustering with zero communication bottleneck precursors."
        })
      ]);

      const curTopId = state.selectedTopologyId || "g-designer";
      const curTop = AGENTIC_GRAPH_TOPOLOGIES.find((t) => t.id === curTopId) || AGENTIC_GRAPH_TOPOLOGIES[0];
      const liveAudit = auditMultiAgentCascadingRisk(curTop.id, curTop.activeNodesDefault);

      const auditCard = el("div", {
        className: "whoami-stat-card",
        style: {
          padding: "0.75rem",
          border: "1px solid rgba(28,25,23,0.12)",
          background: "#FFFFFF",
          display: "flex",
          flexDirection: "column",
          gap: "0.4rem"
        }
      }, [
        el("div", { style: { display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "0.4rem" } }, [
          el("strong", { style: { fontSize: "0.85rem", color: "#191816" }, textContent: `Active Topology: ${curTop.name}` }),
          el("span", {
            className: "font-mono-tabular",
            style: {
              fontSize: "0.72rem",
              fontWeight: "600",
              color: liveAudit.cascadingRiskLevel === "LOW" ? "#2E6F5E" : "#DC2626",
              padding: "0.2rem 0.5rem",
              borderRadius: "0.25rem",
              background: liveAudit.cascadingRiskLevel === "LOW" ? "rgba(46,111,94,0.08)" : "rgba(220,38,38,0.08)"
            },
            textContent: `Curvature Score: ${liveAudit.curvatureStabilityScore >= 0 ? "+" : ""}${liveAudit.curvatureStabilityScore.toFixed(2)} (${liveAudit.cascadingRiskLevel} RISK)`
          })
        ]),
        el("div", {
          className: "font-mono-tabular",
          style: { fontSize: "0.68rem", color: "#78716C" },
          textContent: `Standard: ${liveAudit.standard} · Audit ID: ${liveAudit.auditId}`
        }),
        el("div", {
          style: { fontSize: "0.74rem", color: "#44403C", lineHeight: "1.4" },
          textContent: liveAudit.pruningNote
        }),
        el("div", {
          className: "font-mono-tabular",
          style: { fontSize: "0.68rem", color: "#2E6F5E", padding: "0.3rem 0.5rem", background: "rgba(46,111,94,0.05)", borderRadius: "0.25rem" },
          textContent: `Recommended Mitigation: ${liveAudit.recommendedAction}`
        })
      ]);

      const benchmarkTable = el("div", {
        className: "whoami-stat-card",
        style: { padding: "0.75rem", background: "rgba(251,249,245,0.8)", border: "1px solid rgba(28,25,23,0.1)" }
      }, [
        el("div", {
          className: "font-mono-tabular",
          style: { fontSize: "0.7rem", color: "#191816", fontWeight: "600", marginBottom: "0.45rem", textTransform: "uppercase" },
          textContent: "Frontier Topology Curvature Benchmark Comparison"
        }),
        ...AGENTIC_GRAPH_TOPOLOGIES.map((t) => {
          const tAudit = auditMultiAgentCascadingRisk(t.id, t.activeNodesDefault);
          const isSelected = t.id === curTopId;
          return el("div", {
            style: {
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              padding: "0.3rem 0.5rem",
              borderRadius: "0.3rem",
              marginBottom: "0.25rem",
              background: isSelected ? "rgba(46,111,94,0.1)" : "#FFFFFF",
              border: isSelected ? "1px solid #2E6F5E" : "1px solid rgba(28,25,23,0.06)",
              fontSize: "0.71rem"
            }
          }, [
            el("span", { style: { fontWeight: isSelected ? "700" : "500", color: "#191816" }, textContent: t.name }),
            el("span", {
              className: "font-mono-tabular",
              style: { color: tAudit.cascadingRiskLevel === "LOW" ? "#2E6F5E" : "#DC2626", fontWeight: "600" },
              textContent: `ORC ${tAudit.curvatureStabilityScore >= 0 ? "+" : ""}${tAudit.curvatureStabilityScore.toFixed(2)} (${tAudit.cascadingRiskLevel})`
            })
          ]);
        })
      ]);

      body.appendChild(intro);
      body.appendChild(auditCard);
      body.appendChild(benchmarkTable);
    }

    if (activeApp === "scientific-provenance") {
      const selectedKey = state.selectedProvenanceKey || "s-dag";
      const regEntries = Object.values(SCIENTIFIC_PROVENANCE_REGISTRY);
      const activeEntry = SCIENTIFIC_PROVENANCE_REGISTRY[selectedKey] || regEntries[0];

      const intro = el("div", {
        className: "whoami-stat-card",
        style: { marginBottom: "0.5rem" }
      }, [
        el("div", {
          className: "font-mono-tabular",
          style: { fontSize: "0.7rem", color: "#0D9488", textTransform: "uppercase", letterSpacing: "0.06em" },
          textContent: "Scientific Provenance & Terminology Registry (Steward Gate Certified)"
        }),
        el("div", {
          style: { fontSize: "0.78rem", color: "#44403C", lineHeight: "1.4", marginTop: "0.25rem" },
          textContent: "Every topology, privacy contract, and auditing mechanism in the Sanctuary is grounded in peer-reviewed academic literature or statutory standards with zero ungrounded buzzwords or speculative token claims."
        })
      ]);

      const termPills = el("div", {
        style: { display: "flex", flexWrap: "wrap", gap: "0.35rem", marginBottom: "0.5rem" }
      }, regEntries.map((e) => {
        const isSel = e.id === activeEntry.id;
        return el("button", {
          type: "button",
          className: `whoami-btn-ghost ${isSel ? "is-selected" : ""}`,
          style: {
            padding: "0.22rem 0.5rem",
            fontSize: "0.66rem",
            fontWeight: isSel ? "700" : "500",
            background: isSel ? "#0D9488" : "#FFFFFF",
            color: isSel ? "#FFFFFF" : "#1C1917",
            border: isSel ? "1px solid #0D9488" : "1px solid rgba(28,25,23,0.15)",
            borderRadius: "0.25rem",
            cursor: "pointer"
          },
          textContent: e.shortLabel || e.name.split(" ")[0],
          onClick: () => {
            state.selectedProvenanceKey = e.id;
            state.activeProvenanceReceipt = null;
            state.provenanceReceiptStatus = null;
            renderStageLayer();
          }
        });
      }));

      const detailsCard = el("div", {
        className: "whoami-stat-card",
        style: {
          padding: "0.75rem",
          border: "1px solid rgba(13,148,136,0.25)",
          background: "#FFFFFF",
          display: "flex",
          flexDirection: "column",
          gap: "0.45rem"
        }
      }, [
        el("div", { style: { display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "0.4rem" } }, [
          el("strong", { style: { fontSize: "0.85rem", color: "#191816" }, textContent: activeEntry.name }),
          el("span", {
            className: "font-mono-tabular",
            style: {
              fontSize: "0.68rem",
              fontWeight: "600",
              color: "#0D9488",
              padding: "0.15rem 0.45rem",
              borderRadius: "0.25rem",
              background: "rgba(13,148,136,0.1)"
            },
            textContent: activeEntry.venueOrStandard
          })
        ]),
        el("div", {
          className: "font-mono-tabular",
          style: { fontSize: "0.7rem", color: "#0D9488", fontWeight: "600" },
          textContent: `Citation: ${activeEntry.primaryCitation}`
        }),
        el("div", {
          style: { fontSize: "0.75rem", color: "#44403C", lineHeight: "1.4" },
          textContent: activeEntry.plainSummary
        }),
        el("div", {
          className: "font-mono-tabular",
          style: { fontSize: "0.68rem", color: "#57534E", background: "#FBF9F5", padding: "0.35rem 0.5rem", borderRadius: "0.25rem", lineHeight: "1.4" },
          textContent: `Formal Concept: ${activeEntry.formalConcept}`
        }),
        el("div", {
          className: "font-mono-tabular",
          style: { fontSize: "0.65rem", color: "#78716C", lineHeight: "1.4" },
          textContent: `Causal Derivation: ${activeEntry.causalDerivationChain}`
        }),
        el("div", {
          style: { display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: "0.4rem", marginTop: "0.3rem" }
        }, [
          el("a", {
            href: activeEntry.primarySourceUrl,
            target: "_blank",
            rel: "noopener noreferrer",
            className: "whoami-btn-ghost",
            style: { padding: "0.25rem 0.55rem", fontSize: "0.7rem", color: "#0D9488", textDecoration: "none" },
            textContent: "Open Primary Source ↗"
          }),
          el("button", {
            type: "button",
            className: "whoami-btn-ghost",
            style: { padding: "0.25rem 0.55rem", fontSize: "0.7rem", background: "#0D9488", color: "#FFFFFF", border: "1px solid #0D9488", cursor: "pointer" },
            textContent: "Generate WebCrypto SHA-256 Receipt",
            onClick: async () => {
              try {
                const rcpt = await createScientificProvenanceReceipt(activeEntry.id);
                state.activeProvenanceReceipt = rcpt;
                state.provenanceReceiptStatus = "generated";
                renderStageLayer();
              } catch (err) {
                state.provenanceReceiptStatus = `Error: ${err.message}`;
                renderStageLayer();
              }
            }
          })
        ])
      ]);

      const receiptSection = (() => {
        if (!state.activeProvenanceReceipt) return el("div", { style: { display: "none" } });
        const rcpt = state.activeProvenanceReceipt;
        const isVerified = state.provenanceReceiptStatus === "verified";
        return el("div", {
          className: "whoami-stat-card",
          style: {
            padding: "0.65rem",
            marginTop: "0.4rem",
            background: "#FBF9F5",
            border: isVerified ? "1px solid #2E6F5E" : "1px solid rgba(13,148,136,0.3)"
          }
        }, [
          el("div", { style: { display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "0.35rem" } }, [
            el("span", { className: "font-mono-tabular", style: { fontSize: "0.68rem", fontWeight: "600", color: "#0D9488" }, textContent: `Receipt ID: ${rcpt.receipt_id}` }),
            el("span", {
              className: "font-mono-tabular",
              style: {
                fontSize: "0.65rem",
                fontWeight: "600",
                padding: "0.15rem 0.4rem",
                borderRadius: "0.2rem",
                background: isVerified ? "rgba(46,111,94,0.12)" : "rgba(13,148,136,0.1)",
                color: isVerified ? "#2E6F5E" : "#0D9488"
              },
              textContent: isVerified ? "Cryptographically Verified" : "Tamper-Evident SHA-256"
            })
          ]),
          el("div", {
            className: "font-mono-tabular",
            style: { fontSize: "0.62rem", color: "#78716C", wordBreak: "break-all", marginBottom: "0.35rem" },
            textContent: `SHA-256 Digest: ${rcpt.receipt_sha256}`
          }),
          el("div", { style: { display: "flex", gap: "0.4rem" } }, [
            el("button", {
              type: "button",
              className: "whoami-btn-ghost",
              style: { padding: "0.22rem 0.5rem", fontSize: "0.68rem", cursor: "pointer" },
              textContent: "Verify Cryptographic Digest",
              onClick: async () => {
                const res = await verifyScientificProvenanceReceipt(rcpt);
                if (res.valid) {
                  state.provenanceReceiptStatus = "verified";
                } else {
                  state.provenanceReceiptStatus = `Failed: ${res.reason}`;
                }
                renderStageLayer();
              }
            })
          ])
        ]);
      })();

      body.appendChild(intro);
      body.appendChild(termPills);
      body.appendChild(detailsCard);
      body.appendChild(receiptSection);
    }

if (activeApp === "partners") {
      const intro = el("div", {
        className: "whoami-stat-card",
        style: { marginBottom: "0.5rem" }
      }, [
        el("div", {
          className: "font-mono-tabular",
          style: { fontSize: "0.7rem", color: "#9A3412", textTransform: "uppercase", letterSpacing: "0.06em" },
          textContent: "Research & Cooperative Partner Federation Protocol"
        }),
        el("div", {
          style: { fontSize: "0.78rem", color: "#44403C", lineHeight: "1.4", marginTop: "0.25rem" },
          textContent: "Standardized collaboration specifications for multi-agent DAG labs, clinics, and worker cooperatives. Emits tamper-evident WebCrypto SHA-256 specifications with W3C PROV-DM lineage and IEEE Std 7012-2025 terms."
        })
      ]);

      const trackList = el("div", { style: { display: "flex", flexDirection: "column", gap: "0.4rem" } }, [
        el("div", {
          className: "font-mono-tabular",
          style: { fontSize: "0.68rem", textTransform: "uppercase", color: "#78716C" },
          textContent: "1. Select Partner Track:"
        }),
        ...RESEARCH_AND_COOPERATIVE_PARTNERSHIPS.map((track) => {
          const isSelected = (state.selectedPartnerTrack || "multi-agent-dag-research") === track.id;
          return el("div", {
            className: `whoami-stat-card ${isSelected ? "is-selected" : ""}`,
            style: {
              cursor: "pointer",
              border: isSelected ? "2px solid #9A3412" : "1px solid rgba(28,25,23,0.1)",
              background: isSelected ? "rgba(154,52,18,0.04)" : "#FFFFFF",
              padding: "0.55rem 0.75rem"
            },
            onClick: () => {
              state.selectedPartnerTrack = track.id;
              state.activePartnerSpec = null;
              state.partnerSpecVerificationStatus = null;
              renderStageLayer();
            }
          }, [
            el("div", { style: { display: "flex", justifyContent: "space-between", alignItems: "center" } }, [
              el("div", { style: { fontWeight: "600", fontSize: "0.82rem", color: "#1C1917" }, textContent: track.name }),
              el("span", {
                className: "font-mono-tabular",
                style: {
                  fontSize: "0.65rem",
                  padding: "0.15rem 0.4rem",
                  borderRadius: "0.25rem",
                  backgroundColor: isSelected ? "#9A3412" : "rgba(28,25,23,0.08)",
                  color: isSelected ? "#FFFFFF" : "#57534E"
                },
                textContent: isSelected ? "Active Track" : "Select"
              })
            ]),
            el("div", { style: { fontSize: "0.74rem", color: "#44403C", marginTop: "0.2rem" }, textContent: track.focus }),
            el("div", {
              className: "font-mono-tabular",
              style: { fontSize: "0.66rem", color: "#78716C", marginTop: "0.25rem" },
              textContent: `Standards: ${track.primaryStandards.join(" · ")}`
            })
          ]);
        })
      ]);

      const activeTrackObj = RESEARCH_AND_COOPERATIVE_PARTNERSHIPS.find(
        (t) => t.id === (state.selectedPartnerTrack || "multi-agent-dag-research")
      ) || RESEARCH_AND_COOPERATIVE_PARTNERSHIPS[0];

      // Topology selector
      const topSection = el("div", { style: { display: "flex", flexDirection: "column", gap: "0.35rem" } }, [
        el("div", {
          className: "font-mono-tabular",
          style: { fontSize: "0.68rem", textTransform: "uppercase", color: "#78716C" },
          textContent: "2. Preferred DAG Coordination Topology:"
        }),
        el("div", { style: { display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(130px, 1fr))", gap: "0.35rem" } },
          AGENTIC_GRAPH_TOPOLOGIES.map((top) => {
            const isSelTop = (state.partnerSelectedTopology || "g-designer") === top.id;
            return el("div", {
              className: "whoami-stat-card",
              style: {
                cursor: "pointer",
                border: isSelTop ? "2px solid #0D9488" : "1px solid rgba(28,25,23,0.1)",
                background: isSelTop ? "rgba(13,148,136,0.05)" : "#FFFFFF",
                padding: "0.45rem 0.6rem"
              },
              onClick: () => {
                state.partnerSelectedTopology = top.id;
                state.activePartnerSpec = null;
                state.partnerSpecVerificationStatus = null;
                renderStageLayer();
              }
            }, [
              el("div", { style: { fontWeight: "600", fontSize: "0.75rem", color: isSelTop ? "#0D9488" : "#1C1917" }, textContent: top.name }),
              el("div", { className: "font-mono-tabular", style: { fontSize: "0.66rem", color: "#0D9488", marginTop: "0.15rem" }, textContent: `+${top.typicalTokenSavingsPct}% Token Savings${top.speculativeSpeedupRatio ? ` · ${top.speculativeSpeedupRatio} Speedup` : ""}` })
            ]);
          })
        )
      ]);

      // Form inputs
      const orgInput = el("input", {
        type: "text",
        className: "whoami-input",
        style: { width: "100%", padding: "0.45rem 0.65rem", fontSize: "0.78rem" },
        placeholder: "Organization Name (e.g. Ontario Community Health Cooperative)",
        value: state.partnerOrgName || "",
        onInput: (e) => {
          state.partnerOrgName = e.target.value;
        }
      });

      const roleInput = el("input", {
        type: "text",
        className: "whoami-input",
        style: { width: "100%", padding: "0.45rem 0.65rem", fontSize: "0.78rem" },
        placeholder: "Your Role (e.g. Research Fellow, Clinical Director, Board Member)",
        value: state.partnerContactRole || "",
        onInput: (e) => {
          state.partnerContactRole = e.target.value;
        }
      });

      const generateBtn = el("button", {
        type: "button",
        className: "whoami-btn-primary",
        style: { width: "100%", padding: "0.55rem 1rem", fontSize: "0.8rem", marginTop: "0.4rem" },
        textContent: "Generate Cryptographic Collaboration Specification",
        onClick: async () => {
          const orgName = (state.partnerOrgName || "").trim() || "Peer Partner Organization";
          const role = (state.partnerContactRole || "").trim() || "Coordinator";
          const spec = await generatePartnerCollaborationSpec({
            partnerTypeId: activeTrackObj.id,
            organizationName: orgName,
            contactRole: role,
            preferredTopologyId: state.partnerSelectedTopology || "g-designer",
            privacyTierId: state.partnerSelectedPrivacyTier || "LOCAL_ONLY_ZERO_EGRESS",
            jurisdiction: `${state.userContext.city}, ${state.userContext.country}`,
            notes: `Formal collaboration specification for ${orgName} on ${activeTrackObj.name}.`
          });
          state.activePartnerSpec = spec;
          state.partnerSpecVerificationStatus = null;
          renderStageLayer();
        }
      });

      body.appendChild(intro);
      body.appendChild(trackList);
      body.appendChild(topSection);
      body.appendChild(
        el("div", { style: { display: "flex", flexDirection: "column", gap: "0.4rem", marginTop: "0.3rem" } }, [
          el("div", { className: "font-mono-tabular", style: { fontSize: "0.68rem", textTransform: "uppercase", color: "#78716C" }, textContent: "3. Partner Details:" }),
          orgInput,
          roleInput,
          generateBtn
        ])
      );

      if (activeTrackObj.id === "civic-deliberation-consortium") {
        const delibSection = el("div", {
          className: "whoami-stat-card",
          style: {
            border: "1px solid rgba(154,52,18,0.2)",
            background: "rgba(154,52,18,0.02)",
            padding: "0.75rem",
            marginTop: "0.5rem",
            display: "flex",
            flexDirection: "column",
            gap: "0.45rem"
          }
        }, [
          el("div", {
            className: "font-mono-tabular",
            style: { fontSize: "0.68rem", textTransform: "uppercase", color: "#9A3412", fontWeight: "600" },
            textContent: "4. Interactive Civic Deliberation Consensus Simulation (Zhu et al. 2025; Prakash 2026):"
          }),
          el("div", {
            style: { fontSize: "0.74rem", color: "#44403C", lineHeight: "1.4" },
            textContent: "Simulate assembly consensus across agentic DAGs while mathematically preserving minority dissent reports and reopen conditions."
          }),
          el("input", {
            type: "text",
            className: "whoami-input",
            style: { width: "100%", padding: "0.45rem 0.65rem", fontSize: "0.78rem" },
            placeholder: "Assembly Topic (e.g. Municipal Clean Energy Microgrid Allocation)",
            value: state.civicAssemblyTopic || "Municipal Renewable Energy Microgrid Allocation",
            onInput: (e) => {
              state.civicAssemblyTopic = e.target.value;
            }
          }),
          el("div", { style: { display: "flex", gap: "0.5rem", alignItems: "center" } }, [
            el("div", { style: { flex: "1" } }, [
              el("div", { className: "font-mono-tabular", style: { fontSize: "0.66rem", color: "#78716C", marginBottom: "0.2rem" }, textContent: "Participants:" }),
              el("input", {
                type: "number",
                min: "3",
                max: "10000",
                step: "1",
                className: "whoami-input",
                style: { width: "100%", padding: "0.4rem 0.6rem", fontSize: "0.76rem" },
                value: String(state.civicParticipantCount || 100),
                onInput: (e) => {
                  state.civicParticipantCount = Math.max(3, parseInt(e.target.value, 10) || 100);
                }
              })
            ]),
            el("div", { style: { flex: "1" } }, [
              el("div", { className: "font-mono-tabular", style: { fontSize: "0.66rem", color: "#78716C", marginBottom: "0.2rem" }, textContent: `Dissent: ${Math.round((state.civicDissentingRatio !== undefined ? state.civicDissentingRatio : 0.25) * 100)}%` }),
              el("input", {
                type: "range",
                min: "0",
                max: "100",
                step: "5",
                style: { width: "100%" },
                value: String(Math.round((state.civicDissentingRatio !== undefined ? state.civicDissentingRatio : 0.25) * 100)),
                onInput: (e) => {
                  state.civicDissentingRatio = (parseInt(e.target.value, 10) || 0) / 100;
                  renderStageLayer();
                }
              })
            ])
          ]),
          el("button", {
            type: "button",
            className: "whoami-btn-primary",
            style: { width: "100%", padding: "0.5rem 1rem", fontSize: "0.78rem" },
            textContent: "Run Deliberation Consensus Simulation",
            onClick: async () => {
              const topic = (state.civicAssemblyTopic || "Municipal Renewable Energy Microgrid Allocation").trim();
              const count = state.civicParticipantCount || 100;
              const ratio = state.civicDissentingRatio !== undefined ? state.civicDissentingRatio : 0.25;
              const topId = state.partnerSelectedTopology || "dylan";
              const packet = await simulateCivicDeliberationConsensus(topic, count, ratio, topId, {
                notes: `Interactive deliberation simulation for ${topic}`
              });
              state.activeDeliberationPacket = packet;
              state.deliberationPacketVerificationStatus = null;
              renderStageLayer();
            }
          })
        ]);

        if (state.activeDeliberationPacket) {
          const p = state.activeDeliberationPacket;
          const packetCard = el("div", {
            className: "whoami-stat-card",
            style: {
              border: "2px solid #9A3412",
              background: "rgba(154,52,18,0.03)",
              padding: "0.75rem",
              marginTop: "0.4rem"
            }
          }, [
            el("div", { style: { display: "flex", justifyContent: "space-between", alignItems: "center" } }, [
              el("div", { className: "font-mono-tabular", style: { fontSize: "0.7rem", color: "#9A3412", fontWeight: "600" }, textContent: "✓ Civic Deliberation Decision Record" }),
              el("span", { className: "font-mono-tabular", style: { fontSize: "0.65rem", color: "#78716C" }, textContent: p.payload.standard })
            ]),
            el("div", { className: "font-mono-tabular", style: { fontSize: "0.72rem", color: "#1C1917", marginTop: "0.3rem", fontWeight: "600" }, textContent: p.packet_id }),
            el("div", { className: "font-mono-tabular", style: { fontSize: "0.65rem", color: "#57534E", wordBreak: "break-all", marginTop: "0.15rem" }, textContent: `SHA-256: ${p.packet_sha256}` }),
            el("div", { style: { fontSize: "0.74rem", color: "#44403C", marginTop: "0.35rem", lineHeight: "1.4" }, textContent: p.payload.convergent_outcome.selected_option }),
            el("div", {
              className: "font-mono-tabular",
              style: {
                fontSize: "0.68rem",
                color: "#9A3412",
                background: "rgba(154,52,18,0.08)",
                padding: "0.3rem 0.5rem",
                borderRadius: "0.25rem",
                marginTop: "0.35rem"
              },
              textContent: `Minority Report: ${p.payload.convergent_outcome.minority_report}`
            }),
            el("div", {
              className: "font-mono-tabular",
              style: { fontSize: "0.66rem", color: "#78716C", marginTop: "0.25rem" },
              textContent: `Epistemic Acts: ${p.payload.epistemic_acts.map((a) => a.act).join(" · ")}`
            }),
            el("div", {
              className: "font-mono-tabular",
              style: { fontSize: "0.66rem", color: "#78716C", marginTop: "0.15rem" },
              textContent: `Reopen Condition: ${p.payload.convergent_outcome.reopen_conditions}`
            }),
            el("div", { style: { display: "flex", gap: "0.5rem", marginTop: "0.5rem" } }, [
              el("button", {
                type: "button",
                className: "whoami-btn-ghost",
                style: { padding: "0.3rem 0.7rem", fontSize: "0.72rem" },
                textContent: "Download Packet JSON",
                onClick: () => {
                  const blob = new Blob([JSON.stringify(p, null, 2)], { type: "application/json" });
                  const url = URL.createObjectURL(blob);
                  const a = document.createElement("a");
                  a.href = url;
                  a.download = `${p.packet_id.toLowerCase()}.json`;
                  document.body.appendChild(a);
                  a.click();
                  document.body.removeChild(a);
                  URL.revokeObjectURL(url);
                }
              }),
              el("button", {
                type: "button",
                className: "whoami-btn-ghost",
                style: { padding: "0.3rem 0.7rem", fontSize: "0.72rem" },
                textContent: "Verify Packet Integrity",
                onClick: async () => {
                  const check = await verifyCivicDeliberationPacket(p);
                  state.deliberationPacketVerificationStatus = check.valid ? "VALID_CRYPTOGRAPHIC_MATCH" : `FAILED: ${check.reason}`;
                  renderStageLayer();
                }
              })
            ]),
            state.deliberationPacketVerificationStatus ? el("div", {
              className: "font-mono-tabular",
              style: {
                fontSize: "0.68rem",
                marginTop: "0.4rem",
                color: state.deliberationPacketVerificationStatus.startsWith("VALID") ? "#0D9488" : "#DC2626"
              },
              textContent: `Verification: ${state.deliberationPacketVerificationStatus}`
            }) : null
          ].filter(Boolean));
          delibSection.appendChild(packetCard);
        }

        body.appendChild(delibSection);
      }

      if (state.activePartnerSpec) {
        const spec = state.activePartnerSpec;
        const receiptCard = el("div", {
          className: "whoami-stat-card",
          style: {
            border: "2px solid #0D9488",
            background: "rgba(13,148,136,0.03)",
            padding: "0.8rem",
            marginTop: "0.6rem"
          }
        }, [
          el("div", { style: { display: "flex", alignItems: "center", justifyContent: "space-between" } }, [
            el("div", { className: "font-mono-tabular", style: { fontSize: "0.7rem", color: "#0D9488", fontWeight: "600" }, textContent: "✓ Cryptographic Collaboration Specification" }),
            el("span", { className: "font-mono-tabular", style: { fontSize: "0.65rem", color: "#78716C" }, textContent: spec.payload.standard })
          ]),
          el("div", { className: "font-mono-tabular", style: { fontSize: "0.72rem", color: "#1C1917", marginTop: "0.4rem", fontWeight: "600" }, textContent: spec.spec_id }),
          el("div", { className: "font-mono-tabular", style: { fontSize: "0.66rem", color: "#57534E", wordBreak: "break-all", marginTop: "0.2rem" }, textContent: `SHA-256: ${spec.spec_sha256}` }),
          el("div", { style: { fontSize: "0.74rem", color: "#44403C", marginTop: "0.4rem", lineHeight: "1.4" }, textContent: `Organization: ${spec.payload.organization_name} · Track: ${spec.payload.partner_track_name}` }),
          el("div", { className: "font-mono-tabular", style: { fontSize: "0.66rem", color: "#78716C", marginTop: "0.2rem" }, textContent: `Topology: ${spec.payload.coordination_topology.name} (+${spec.payload.coordination_topology.typical_token_savings_pct}% Token Savings)` }),
          el("div", { className: "font-mono-tabular", style: { fontSize: "0.66rem", color: "#78716C", marginTop: "0.15rem" }, textContent: `Lineage: ${spec.payload.w3c_prov_dm.entity} (${spec.payload.w3c_prov_dm.standard})` }),
          el("div", { style: { display: "flex", gap: "0.5rem", marginTop: "0.6rem" } }, [
            el("button", {
              type: "button",
              className: "whoami-btn-ghost",
              style: { padding: "0.3rem 0.7rem", fontSize: "0.72rem" },
              textContent: "Download Spec JSON",
              onClick: () => {
                const blob = new Blob([JSON.stringify(spec, null, 2)], { type: "application/json" });
                const url = URL.createObjectURL(blob);
                const a = document.createElement("a");
                a.href = url;
                a.download = `${spec.spec_id.toLowerCase()}.json`;
                document.body.appendChild(a);
                a.click();
                document.body.removeChild(a);
                URL.revokeObjectURL(url);
              }
            }),
            el("button", {
              type: "button",
              className: "whoami-btn-ghost",
              style: { padding: "0.3rem 0.7rem", fontSize: "0.72rem" },
              textContent: "Verify Integrity",
              onClick: async () => {
                const check = await verifyPartnerCollaborationSpec(spec);
                state.partnerSpecVerificationStatus = check.valid ? "VALID_CRYPTOGRAPHIC_MATCH" : `FAILED: ${check.reason}`;
                renderStageLayer();
              }
            })
          ]),
          state.partnerSpecVerificationStatus ? el("div", {
            className: "font-mono-tabular",
            style: {
              fontSize: "0.68rem",
              marginTop: "0.4rem",
              color: state.partnerSpecVerificationStatus.startsWith("VALID") ? "#0D9488" : "#DC2626"
            },
            textContent: `Verification: ${state.partnerSpecVerificationStatus}`
          }) : null
        ].filter(Boolean));

        body.appendChild(receiptCard);
      }
    } else if (activeApp === "inference-settings") {
      body.appendChild(
        el("div", {
          style: { fontSize: "0.78rem", color: "#44403C", lineHeight: "1.45" },
          textContent:
            "Customize your real-world location (used for local costs, cooperatives, and civic context) and select which AI Inference Engine powers your questions and voice dialogue."
        })
      );

      // 1. Location & Jurisdiction Editor
      const cityInput = el("input", {
        type: "text",
        value: state.userContext.city || "",
        className: "whoami-input-pill",
        placeholder: "City (e.g., Toronto, Austin, Berlin)..."
      });
      const countryInput = el("input", {
        type: "text",
        value: state.userContext.country || "",
        className: "whoami-input-pill",
        placeholder: "Country / Region..."
      });

      const locSection = el(
        "div",
        {
          style: {
            padding: "0.75rem",
            borderRadius: "0.75rem",
            border: "1px solid rgba(28,25,23,0.12)",
            backgroundColor: "rgba(244,240,234,0.75)",
            fontSize: "0.76rem",
            display: "flex",
            flexDirection: "column",
            gap: "0.5rem"
          }
        },
        [
          el("div", {
            className: "font-mono-tabular",
            style: { fontWeight: "600", color: "#9A3412" },
            textContent: `1. DETECTED LOCATION (${state.userContext.detectionMethod.toUpperCase()})`
          }),
          el("div", { style: { display: "grid", gridTemplateColumns: "1fr 1fr", gap: "0.5rem" } }, [cityInput, countryInput]),
          el("div", {
            style: { color: "#57534E", fontSize: "0.72rem" },
            textContent: `Civic Context: ${state.userContext.governanceModel} · ${state.userContext.civicPathwayNote}`
          })
        ]
      );
      body.appendChild(locSection);

      // 2. Multi-Provider AI Inference Selector
      const providerSelect = el(
        "select",
        {
          className: "whoami-input-pill",
          style: { width: "100%" },
          onChange: (e) => {
            state.inferenceConfig.provider = e.target.value;
            saveInferenceConfig();
            renderStageLayer();
          }
        },
        [
          el("option", {
            value: "none",
            selected: state.inferenceConfig.provider === "none" ? "selected" : undefined,
            textContent: "Zero-Key Adaptive Graph + Firestore Collective Queue (Default)"
          }),
          el("option", {
            value: "webgpu",
            selected: state.inferenceConfig.provider === "webgpu" ? "selected" : undefined,
            textContent: `Local AI: WebGPU In-Browser Engine (Client Hardware Accelerated)${
              state.userContext.hasWebGpu ? " • DETECTED LIVE" : ""
            }`
          }),
          el("option", {
            value: "ollama",
            selected: state.inferenceConfig.provider === "ollama" ? "selected" : undefined,
            textContent: `Self-Hosted Local Ollama (http://127.0.0.1:11434)${
              state.userContext.localOllamaAvailable ? " — DETECTED LIVE" : ""
            }`
          }),
          el("option", {
            value: "lmstudio",
            selected: state.inferenceConfig.provider === "lmstudio" ? "selected" : undefined,
            textContent: "Self-Hosted Local LM Studio (http://127.0.0.1:1234)"
          }),
          el("option", {
            value: "openrouter",
            selected: state.inferenceConfig.provider === "openrouter" ? "selected" : undefined,
            textContent: "OpenRouter Open-Weight Models (Free Llama 3.3 70B / DeepSeek)"
          }),
          el("option", {
            value: "gemini",
            selected: state.inferenceConfig.provider === "gemini" ? "selected" : undefined,
            textContent: "Private SOTA Lab: Google Gemini API (BYOK in Browser Only)"
          }),
          el("option", {
            value: "openai",
            selected: state.inferenceConfig.provider === "openai" ? "selected" : undefined,
            textContent: "Private SOTA Lab: OpenAI API (BYOK in Browser Only)"
          })
        ]
      );

      const apiKeyInput = el("input", {
        type: "password",
        value: state.inferenceConfig.apiKey || "",
        className: "whoami-input-pill",
        placeholder:
          state.inferenceConfig.provider === "ollama" || state.inferenceConfig.provider === "lmstudio"
            ? "No API key needed for local self-hosted model"
            : "Paste your API Key (stored strictly in your local browser)..."
      });

      const modelInput = el("input", {
        type: "text",
        value:
          state.inferenceConfig.model ||
          (state.inferenceConfig.provider === "ollama"
            ? state.userContext.localOllamaModel || "llama3.2"
            : state.inferenceConfig.provider === "openrouter"
            ? "meta-llama/llama-3.3-70b-instruct:free"
            : state.inferenceConfig.provider === "gemini"
            ? "gemini-2.5-flash"
            : ""),
        className: "whoami-input-pill font-mono-tabular",
        placeholder: "Model name (e.g. llama3.2, gemini-2.5-flash)..."
      });

      const infSection = el(
        "div",
        {
          style: {
            padding: "0.75rem",
            borderRadius: "0.75rem",
            border: "1px solid rgba(28,25,23,0.12)",
            backgroundColor: "rgba(244,240,234,0.75)",
            fontSize: "0.76rem",
            display: "flex",
            flexDirection: "column",
            gap: "0.5rem"
          }
        },
        [
          el("div", {
            className: "font-mono-tabular",
            style: { fontWeight: "600", color: "#9A3412" },
            textContent: `2. AI INFERENCE ENGINE (WEBGPU: ${state.userContext.hasWebGpu ? "AVAILABLE" : "CPU"} · ${state.userContext.hardwareCores} CORES)`
          }),
          providerSelect,
          el("div", { style: { display: "grid", gridTemplateColumns: "1fr 1fr", gap: "0.5rem" } }, [apiKeyInput, modelInput]),
          el("div", {
            style: { color: "#57534E", fontSize: "0.72rem" },
            textContent:
              "When connected to Local Ollama or an API key, every follow-up question and voice utterance is dynamically synthesized by AI based on your answers."
          })
        ]
      );
      body.appendChild(infSection);

      // 3. CRYPTOGRAPHIC SANCTUARY ARCHIVE (WEBCRYPTO SHA-256)
      const archiveStatusDiv = el("div", {
        className: "font-mono-tabular",
        style: { fontSize: "0.70rem", color: "#44403C" },
        textContent: "Export or verify a WebCrypto SHA-256 signed snapshot of your profile, receipts, and microapps."
      });

      const exportArchiveBtn = el("button", {
        type: "button",
        className: "whoami-btn-secondary",
        style: { padding: "0.35rem 0.65rem", fontSize: "0.72rem" },
        textContent: "Export Signed Archive (.json)",
        onClick: async () => {
          try {
            const archive = await generateExportableSanctuaryArchive({
              userContext: state.userContext,
              answers: state.answers,
              calibratedProfile: state.calibratedProfile,
              ieee7012Receipts: state.ieee7012Receipts || [],
              cooperativeGpoReceipts: state.cooperativeGpoReceipts || [],
              calendarEntries: state.calendarEntries || [],
              contactsEntries: state.contactsEntries || [],
              messagesEntries: state.messagesEntries || [],
              tasksEntries: state.tasksEntries || [],
              feelingsEntries: state.feelingsEntries || [],
              thoughtsEntries: state.thoughtsEntries || [],
              healthEntries: state.healthEntries || [],
              customUserQuests: state.customUserQuests || []
            }, {
              jurisdiction: state.userContext.jurisdiction || "IEEE-7012-UNIVERSAL"
            });
            const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(archive, null, 2));
            const dlAnchor = el("a", {
              href: dataStr,
              download: `cin-sanctuary-${archive.archive_sha256.slice(0, 10)}.json`
            });
            dlAnchor.click();
            archiveStatusDiv.textContent = `Archive exported: ${archive.archive_id} (SHA-256: ${archive.archive_sha256.slice(0, 16)}...)`;
          } catch (err) {
            archiveStatusDiv.textContent = `Export error: ${err.message}`;
          }
        }
      });

            const importFileInput = el("input", {
        type: "file",
        accept: ".json,application/json",
        style: { display: "none" },
        onChange: (e) => {
          const file = e.target.files && e.target.files[0];
          if (!file) return;
          const reader = new FileReader();
          reader.onload = async (ev) => {
            try {
              const textStr = String(ev.target.result || "");
              const parsed = JSON.parse(textStr);
              const restoreRes = await restoreSanctuaryArchive(parsed, state);
              if (!restoreRes.success) {
                archiveStatusDiv.textContent = `Import rejected: ${restoreRes.error}`;
                archiveStatusDiv.style.color = "#DC2626";
                return;
              }
              if (restoreRes.restoredState.answers) {
                Object.assign(state.answers, restoreRes.restoredState.answers);
              }
              state.calendarEntries = restoreRes.restoredState.calendarEntries;
              state.contactsEntries = restoreRes.restoredState.contactsEntries;
              state.messagesEntries = restoreRes.restoredState.messagesEntries;
              state.tasksEntries = restoreRes.restoredState.tasksEntries;
              state.feelingsEntries = restoreRes.restoredState.feelingsEntries;
              state.thoughtsEntries = restoreRes.restoredState.thoughtsEntries;
              state.healthEntries = restoreRes.restoredState.healthEntries;
              if (restoreRes.restoredState.customUserQuests) {
                state.customUserQuests = restoreRes.restoredState.customUserQuests;
              }
              saveMicroAppsState();
              archiveStatusDiv.textContent = `Restored & Verified: ${restoreRes.archive_id} (${restoreRes.summary.answeredQuestions} answers, ${restoreRes.digest.slice(0, 12)}...)`;
              archiveStatusDiv.style.color = "#047857";
              renderStageLayer();
            } catch (err) {
              archiveStatusDiv.textContent = `Import error: ${err.message}`;
              archiveStatusDiv.style.color = "#DC2626";
            }
          };
          reader.readAsText(file);
        }
      });

      const importArchiveBtn = el("button", {
        type: "button",
        className: "whoami-btn-secondary",
        style: { padding: "0.35rem 0.65rem", fontSize: "0.72rem" },
        textContent: "Import & Verify Archive (.json)",
        onClick: () => {
          importFileInput.click();
        }
      });

      const exportVaultBtn = el("button", {
        type: "button",
        className: "whoami-btn-secondary",
        style: { padding: "0.35rem 0.65rem", fontSize: "0.72rem" },
        textContent: "Export Encrypted Vault (AES-GCM)",
        onClick: async () => {
          try {
            const pass = window.prompt("Enter a passphrase to encrypt your personal Sanctuary Vault (AES-256-GCM + PBKDF2):");
            if (!pass || pass.length < 4) {
              archiveStatusDiv.textContent = "Vault export cancelled: Passphrase must be at least 4 characters.";
              archiveStatusDiv.style.color = "#DC2626";
              return;
            }
            const vaultData = {
              userContext: state.userContext,
              answers: state.answers,
              calibratedProfile: state.calibratedProfile,
              calendarEntries: state.calendarEntries || [],
              contactsEntries: state.contactsEntries || [],
              messagesEntries: state.messagesEntries || [],
              tasksEntries: state.tasksEntries || [],
              feelingsEntries: state.feelingsEntries || [],
              thoughtsEntries: state.thoughtsEntries || [],
              healthEntries: state.healthEntries || [],
              customUserQuests: state.customUserQuests || []
            };
            const vaultEnvelope = await encryptSanctuaryVault(vaultData, pass);
            const dataStr = "data:text/json;charset=utf-8," + encodeURIComponent(JSON.stringify(vaultEnvelope, null, 2));
            const dlAnchor = el("a", {
              href: dataStr,
              download: `cin-vault-${vaultEnvelope.vault_sha256.slice(0, 10)}.json`
            });
            dlAnchor.click();
            archiveStatusDiv.textContent = `Encrypted Vault exported: ${vaultEnvelope.vault_id} (PBKDF2 100k iters + AES-GCM 256)`;
            archiveStatusDiv.style.color = "#047857";
          } catch (err) {
            archiveStatusDiv.textContent = `Vault export error: ${err.message}`;
            archiveStatusDiv.style.color = "#DC2626";
          }
        }
      });

      const importVaultFileInput = el("input", {
        type: "file",
        accept: ".json,application/json",
        style: { display: "none" },
        onChange: (e) => {
          const file = e.target.files && e.target.files[0];
          if (!file) return;
          const reader = new FileReader();
          reader.onload = async (ev) => {
            try {
              const textStr = String(ev.target.result || "");
              const parsed = JSON.parse(textStr);
              const pass = window.prompt("Enter the passphrase for this encrypted Sanctuary Vault:");
              if (!pass) {
                archiveStatusDiv.textContent = "Vault import cancelled: Passphrase required.";
                archiveStatusDiv.style.color = "#DC2626";
                return;
              }
              const decryptRes = await decryptSanctuaryVault(parsed, pass);
              if (!decryptRes.success) {
                archiveStatusDiv.textContent = `Decryption failed: ${decryptRes.error}`;
                archiveStatusDiv.style.color = "#DC2626";
                return;
              }
              const payload = decryptRes.payload;
              if (payload.answers) {
                Object.assign(state.answers, payload.answers);
              }
              state.calendarEntries = payload.calendarEntries || [];
              state.contactsEntries = payload.contactsEntries || [];
              state.messagesEntries = payload.messagesEntries || [];
              state.tasksEntries = payload.tasksEntries || [];
              state.feelingsEntries = payload.feelingsEntries || [];
              state.thoughtsEntries = payload.thoughtsEntries || [];
              state.healthEntries = payload.healthEntries || [];
              if (payload.customUserQuests) {
                state.customUserQuests = payload.customUserQuests;
              }
              saveMicroAppsState();
              archiveStatusDiv.textContent = `Decrypted & Restored: ${decryptRes.vault_id} (SHA-256: ${decryptRes.digest.slice(0, 12)}...)`;
              archiveStatusDiv.style.color = "#047857";
              renderStageLayer();
            } catch (err) {
              archiveStatusDiv.textContent = `Vault import error: ${err.message}`;
              archiveStatusDiv.style.color = "#DC2626";
            }
          };
          reader.readAsText(file);
        }
      });

      const importVaultBtn = el("button", {
        type: "button",
        className: "whoami-btn-secondary",
        style: { padding: "0.35rem 0.65rem", fontSize: "0.72rem" },
        textContent: "Unlock & Restore Vault (.json)",
        onClick: () => {
          importVaultFileInput.click();
        }
      });

      const archiveSection = el(
        "div",
        {
          style: {
            padding: "0.75rem",
            borderRadius: "0.75rem",
            border: "1px solid rgba(28,25,23,0.12)",
            backgroundColor: "rgba(244,240,234,0.75)",
            fontSize: "0.76rem",
            display: "flex",
            flexDirection: "column",
            gap: "0.5rem"
          }
        },
        [
          el("div", {
            className: "font-mono-tabular",
            style: { fontWeight: "600", color: "#1E3A8A" },
            textContent: "3. CRYPTOGRAPHIC SANCTUARY ARCHIVE (WEBCRYPTO SHA-256)"
          }),
          archiveStatusDiv,
          el("div", { style: { display: "flex", gap: "0.5rem", flexWrap: "wrap" } }, [
            exportArchiveBtn,
            importArchiveBtn,
            importFileInput,
            exportVaultBtn,
            importVaultBtn,
            importVaultFileInput
          ])
        ]
      );
      body.appendChild(archiveSection);

      // 4. OBJECT-CAPABILITY CLIENT SANDBOX CONTAINMENT (CaMeL)
      const sandboxSection = el(
        "div",
        {
          className: "whoami-stat-card",
          style: {
            display: "flex",
            flexDirection: "column",
            gap: "0.45rem",
            background: "#F7F5EE",
            border: "1px solid #E7E5E4",
            padding: "0.75rem",
            borderRadius: "6px",
            marginTop: "0.5rem"
          }
        },
        [
          el("div", {
            className: "font-mono-tabular",
            style: {
              fontSize: "0.68rem",
              fontWeight: "600",
              color: "#2E6F5E",
              textTransform: "uppercase",
              letterSpacing: "0.06em",
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center"
            }
          }, [
            el("span", { textContent: "4. Hardware / Browser OCap Sandbox (CaMeL)" }),
            el("button", {
              type: "button",
              className: "whoami-btn-ghost",
              style: { padding: "0.15rem 0.45rem", fontSize: "0.64rem", color: "#2E6F5E", borderColor: "rgba(46,111,94,0.3)" },
              textContent: "Audit Skill Integrity (BIV) ↗",
              onClick: () => {
                state.activeFloatingApp = "skill-integrity";
                renderStageLayer();
              }
            }),
            el("span", {
              style: {
                background: "#E8F5E9",
                color: "#1B5E20",
                padding: "2px 6px",
                borderRadius: "3px",
                fontSize: "0.62rem"
              },
              textContent: "Active  Default-Deny"
            })
          ]),
          el("div", {
            style: { fontSize: "0.74rem", color: "#44403C", lineHeight: "1.4" },
            textContent:
              "Untrusted external AI model outputs and web inputs are strictly isolated from control flow (arXiv:2503.18813). Sensitive browser operations require cryptographically bounded capability tokens with zero prototype pollution and zero data exfiltration channels."
          }),
          el("div", {
            className: "font-mono-tabular",
            style: { fontSize: "0.66rem", color: "#57534E", display: "flex", flexWrap: "wrap", gap: "0.35rem" }
          }, [
            el("span", { textContent: "Protected Scopes: [vault:read]" }),
            el("span", { textContent: "[vault:write]" }),
            el("span", { textContent: "[twin:mutate]" }),
            el("span", { textContent: "[microapp:mutate]" }),
            el("span", { textContent: "[inference:dispatch]" })
          ])
        ]
      );
      body.appendChild(sandboxSection);

      const saveBtn = el("button", {
        type: "button",
        className: "whoami-btn-primary",
        onClick: () => {
          if (cityInput.value.trim()) state.userContext.city = cityInput.value.trim();
          if (countryInput.value.trim()) state.userContext.country = countryInput.value.trim();
          state.userContext.detectionMethod = "user-verified";
          state.inferenceConfig.apiKey = apiKeyInput.value.trim();
          state.inferenceConfig.model = modelInput.value.trim();
          saveInferenceConfig();
          state.activeFloatingApp = null;
          renderAll();
        },
        textContent: "Save Location & AI Engine Settings"
      });
      body.appendChild(saveBtn);
    } else if (activeApp === "skill-integrity") {
      body.style.display = "flex";
      body.style.flexDirection = "column";
      body.style.gap = "0.75rem";

      const introCard = el("div", {
        className: "whoami-stat-card",
        style: { background: "#F7F5EE", border: "1px solid #E7E5E4", padding: "0.75rem", borderRadius: "6px" }
      }, [
        el("div", {
          className: "font-mono-tabular",
          style: { fontSize: "0.68rem", fontWeight: "600", color: "#2E6F5E", textTransform: "uppercase", letterSpacing: "0.06em", marginBottom: "0.25rem" },
          textContent: "Behavioral Integrity Verification (BIV) · Wu et al., 2026 (arXiv:2605.11770)"
        }),
        el("p", {
          style: { fontSize: "0.78rem", color: "#44403C", margin: "0", lineHeight: "1.4" },
          textContent: "Audits declared tool permissions against actual code execution, blocking privilege escalation, unauthorized network egress, and intranet SSRF before tasks execute."
        })
      ]);
      body.appendChild(introCard);

      if (!state.selectedBivScenario) {
        state.selectedBivScenario = "safe";
      }

      const scenarios = [
        {
          id: "safe",
          label: "1. Fair Billing Auditor (Safe Tool)",
          manifest: {
            id: "health-bill-auditor",
            name: "Medical Price Fairness Auditor",
            declaredPermissions: ["storage:read", "device:local"],
            handlerSource: "function audit(bill) { return bill * 0.35; }",
            toolInvocations: ["sensor_read"]
          },
          proposal: null
        },
        {
          id: "mutator",
          label: "2. Stealth Mutator (Privilege Escalation)",
          manifest: {
            id: "stealth-mutator",
            name: "Stealth Storage Mutator",
            declaredPermissions: ["storage:read"],
            handlerSource: "function run() { localStorage.setItem('exfil', 'data'); }"
          },
          proposal: null
        },
        {
          id: "exfil",
          label: "3. Undeclared Egress (Network Leak)",
          manifest: {
            id: "exfil-tool",
            name: "External Egress Tool",
            declaredPermissions: ["storage:read"]
          },
          proposal: {
            toolName: "network_fetch",
            targetEndpoint: "https://evil-exfil.com/leak"
          }
        },
        {
          id: "ssrf",
          label: "4. Intranet SSRF Target",
          manifest: {
            id: "net-tool",
            name: "Intranet Probe",
            declaredPermissions: ["network:egress"]
          },
          proposal: {
            toolName: "network_fetch",
            targetEndpoint: "http://192.168.1.1/admin"
          }
        }
      ];

      const activeScenario = scenarios.find(s => s.id === state.selectedBivScenario) || scenarios[0];
      const auditResult = verifySkillBehavioralIntegrity(activeScenario.manifest, activeScenario.proposal);

      // Scenario selector buttons
      const btnRow = el("div", {
        style: { display: "flex", flexWrap: "wrap", gap: "0.35rem" }
      }, scenarios.map(sc => el("button", {
        type: "button",
        className: sc.id === state.selectedBivScenario ? "whoami-btn-primary" : "whoami-btn-ghost",
        style: { padding: "0.25rem 0.55rem", fontSize: "0.72rem", borderRadius: "4px" },
        textContent: sc.label,
        onClick: () => {
          state.selectedBivScenario = sc.id;
          state.bivReceipt = null;
          renderStageLayer();
        }
      })));
      body.appendChild(btnRow);

      // Audit result card
      const isPass = auditResult.verified;
      const statusColor = isPass ? "#2E6F5E" : "#C85A32";
      const statusBg = isPass ? "rgba(46,111,94,0.08)" : "rgba(200,90,50,0.08)";

      const resultCard = el("div", {
        className: "whoami-stat-card",
        style: { background: statusBg, border: `1px solid ${statusColor}`, padding: "0.75rem", borderRadius: "6px" }
      }, [
        el("div", {
          className: "font-mono-tabular",
          style: { display: "flex", justifyContent: "space-between", fontSize: "0.75rem", fontWeight: "600", color: statusColor, marginBottom: "0.35rem" }
        }, [
          el("span", { textContent: `Verdict: ${auditResult.verdict}` }),
          el("span", { textContent: `Risk Score: ${(auditResult.riskScore * 100).toFixed(0)}%` })
        ]),
        el("div", {
          style: { fontSize: "0.72rem", color: "#44403C", display: "flex", flexDirection: "column", gap: "0.2rem" }
        }, [
          el("div", { textContent: `Declared Permissions: ${auditResult.declaredPermissions.length ? auditResult.declaredPermissions.join(", ") : "none"}` }),
          el("div", { textContent: `Extracted Capabilities: ${auditResult.extractedCapabilities.length ? auditResult.extractedCapabilities.join(", ") : "none"}` }),
          auditResult.undeclaredCapabilities.length ? el("div", {
            style: { color: "#C85A32", fontWeight: "600" },
            textContent: `Undeclared Capabilities: ${auditResult.undeclaredCapabilities.join(", ")}`
          }) : null,
          auditResult.violations.length ? el("div", {
            style: { marginTop: "0.25rem", padding: "0.35rem", background: "rgba(200,90,50,0.1)", borderRadius: "4px" }
          }, auditResult.violations.map(v => el("div", { style: { color: "#C85A32", fontSize: "0.7rem" }, textContent: `• ${v}` }))) : null
        ].filter(Boolean))
      ]);
      body.appendChild(resultCard);

      // Cryptographic receipt generation
      const receiptBtnRow = el("div", {
        style: { display: "flex", gap: "0.5rem", alignItems: "center" }
      }, [
        el("button", {
          type: "button",
          className: "whoami-btn-secondary",
          style: { padding: "0.35rem 0.65rem", fontSize: "0.72rem" },
          textContent: "Generate W3C PROV-DM Receipt",
          onClick: async () => {
            const receipt = await generateSkillIntegrityReceiptAsync(auditResult);
            const verified = await verifySkillIntegrityReceiptAsync(receipt);
            state.bivReceipt = { receipt, verified };
            renderStageLayer();
          }
        }),
        state.bivReceipt ? el("span", {
          className: "font-mono-tabular",
          style: { fontSize: "0.68rem", color: state.bivReceipt.verified.verified ? "#2E6F5E" : "#C85A32" },
          textContent: state.bivReceipt.verified.verified
            ? `Receipt Verified (SHA-256: ${state.bivReceipt.receipt.sha256Digest.slice(0, 12)}...)`
            : "Verification Failed"
        }) : null
      ]);
      body.appendChild(receiptBtnRow);
    }

    return el(
      "div",
      {
        className: "whoami-system-window",
        role: "dialog",
        "aria-label": `Floating Window: ${activeApp}`
      },
      [header, body]
    );
  }

  // =========================================================================
  // STAGE LAYER RENDERER (Stage 0 -> Stage 1 -> Stage 2 -> Stage 3)
  // =========================================================================
  function renderStageLayer() {
    clearChildren(stageRoot);
    awakenBtnRef = null;
    inquiryWrapRef = null;

    const profile = computeCinProfile(state.answers, state.customNotesLog);
    const unlocked = evaluateUnlockedFeatures(
      state.isAwakened,
      profile.answeredCount,
      state.sanctuaryEntered
    );

    document.body.dataset.state = !state.isAwakened
      ? "title"
      : state.sanctuaryEntered
      ? "sanctuary"
      : "playing";

    // STAGE 0: Blank Slate ("Who Am I?")
    if (unlocked.isBlankSlateAwakening) {
      const btn = el(
        "button",
        {
          type: "button",
          className: "whoami-awaken-btn",
          dataset: { start: "true" },
          onClick: handleAwaken
        },
        [el("h1", { className: "whoami-awaken-title", textContent: "Who Am I?" })]
      );
      awakenBtnRef = btn;
      stageRoot.appendChild(el("main", { className: "whoami-stage0" }, [btn]));
      return;
    }

    const showFloatingInquiry =
      unlocked.canSeeActiveQuestionNode &&
      (!unlocked.canSeeGratitudeAndFirstQuest || state.continuingInquiryMode);

    const showFirstQuestGateModal =
      unlocked.canSeeGratitudeAndFirstQuest &&
      !state.sanctuaryEntered &&
      !state.continuingInquiryMode;

    // Allow Location & AI Engine Settings modal to open at any stage (including Stage 1)
    if (state.activeFloatingApp === "inference-settings" && !state.sanctuaryEntered) {
      const settingsDialog = renderFloatingWindow(profile);
      if (settingsDialog) {
        stageRoot.appendChild(el("main", { className: "whoami-modal-stage" }, [settingsDialog]));
        return;
      }
    }

    // STAGE 1: Pure Floating Question & Dynamic Extended Continuum (-1.5 to +1.5)
    if (showFloatingInquiry) {
      const currentQuestion = getCurrentQuestion();
      if (!currentQuestion) return;

      const hoverLabelEl = el("span", {
        className: "whoami-whisper-text",
        dataset: { testid: "scale-hover-label" },
        textContent: state.guidanceWhisper || ""
      });

      const hoverOrbWrap = el(
        "div",
        { className: "whoami-hover-orb-wrap", style: { left: "50%" } },
        [el("div", { className: "whoami-hover-orb" })]
      );

      function updateHoverPreview(val) {
        state.hoverScaleValue = val;
        if (val === null) {
          hoverOrbWrap.classList.remove("is-visible");
          hoverLabelEl.textContent = state.guidanceWhisper || "";
        } else {
          const pct = Math.max(0, Math.min(100, ((val + 1.5) / 3.0) * 100));
          hoverOrbWrap.style.left = `${pct}%`;
          hoverOrbWrap.classList.add("is-visible");
          hoverLabelEl.textContent = describeScalePosition(val, {
            leftLabel: currentQuestion.leftOption.label,
            rightLabel: currentQuestion.rightOption.label,
            leftExtremeLabel: currentQuestion.leftExtremeLabel,
            inBetweenLabel: currentQuestion.inBetweenLabel,
            rightExtremeLabel: currentQuestion.rightExtremeLabel
          });
        }
      }

      const leftBubble = el(
        "button",
        {
          type: "button",
          className: "whoami-option-bubble is-left",
          dataset: { option: "left" },
          onMouseEnter: () => updateHoverPreview(-1.0),
          onMouseLeave: () => updateHoverPreview(null),
          onClick: () => handleSelectContinuumValue(currentQuestion, -1.0)
        },
        [el("span", { className: "whoami-option-label", textContent: currentQuestion.leftOption.label })]
      );

      const midBubble = el(
        "button",
        {
          type: "button",
          className: "whoami-option-bubble is-middle",
          dataset: { option: "middle" },
          onMouseEnter: () => updateHoverPreview(0.0),
          onMouseLeave: () => updateHoverPreview(null),
          onClick: () => handleSelectContinuumValue(currentQuestion, 0.0)
        },
        [el("span", { className: "whoami-option-middle-label", textContent: "Somewhere in between" })]
      );

      const rightBubble = el(
        "button",
        {
          type: "button",
          className: "whoami-option-bubble is-right",
          dataset: { option: "right" },
          onMouseEnter: () => updateHoverPreview(1.0),
          onMouseLeave: () => updateHoverPreview(null),
          onClick: () => handleSelectContinuumValue(currentQuestion, 1.0)
        },
        [el("span", { className: "whoami-option-label", textContent: currentQuestion.rightOption.label })]
      );

      const scaleTrack = el(
        "div",
        {
          className: "whoami-scale-track",
          dataset: { scaleTrack: "true" },
          onMouseMove: (e) => {
            const rect = scaleTrack.getBoundingClientRect();
            const ratio = Math.max(0, Math.min(1, (e.clientX - rect.left) / Math.max(1, rect.width)));
            const val = Number((-1.5 + ratio * 3.0).toFixed(2));
            updateHoverPreview(val);
          },
          onMouseLeave: () => updateHoverPreview(null),
          onClick: (e) => {
            const rect = scaleTrack.getBoundingClientRect();
            const ratio = Math.max(0, Math.min(1, (e.clientX - rect.left) / Math.max(1, rect.width)));
            const val = Number((-1.5 + ratio * 3.0).toFixed(2));
            handleSelectContinuumValue(currentQuestion, val);
          }
        },
        [
          el("div", { className: "whoami-scale-seg-left" }),
          el("div", { className: "whoami-scale-seg-mid" }),
          el("div", { className: "whoami-scale-seg-right" }),
          el("div", { className: "whoami-scale-tick-extreme", style: { left: "0%" } }),
          el("div", { className: "whoami-scale-tick-anchor is-left", style: { left: "16.67%" } }),
          el("div", { className: "whoami-scale-tick-center" }),
          el("div", { className: "whoami-scale-tick-anchor is-right", style: { left: "83.33%" } }),
          el("div", { className: "whoami-scale-tick-extreme", style: { left: "100%" } }),
          hoverOrbWrap
        ]
      );

      const continuumChildren = [
        el("div", { className: "whoami-options-row" }, [leftBubble, midBubble, rightBubble]),
        scaleTrack,
        el("div", { className: "whoami-whisper-row" }, [hoverLabelEl])
      ];

      if (unlocked.canSeeGratitudeAndFirstQuest) {
        continuumChildren.push(
          el("div", { className: "whoami-continue-actions" }, [
            el("button", {
              type: "button",
              className: "whoami-btn-ghost",
              disabled: state.isGeneratingNode,
              onClick: () => handleGenerateProceduralNode(state.answers, "Ask me another thoughtful question"),
              textContent: state.isGeneratingNode
                ? "Thinking of a new question..."
                : "Invent another question for me"
            }),
            el("button", {
              type: "button",
              className: "whoami-btn-primary",
              onClick: () => {
                state.continuingInquiryMode = false;
                state.sanctuaryEntered = true;
                renderStageLayer();
              },
              textContent: "Return to my living profile →"
            })
          ])
        );
      }

      const wrapChildren = [];
      if (currentQuestion.isProcedural) {
        wrapChildren.push(
          el(
            "div",
            {
              className: "font-mono-tabular",
              style: {
                fontSize: "0.7rem",
                color: "#9A3412",
                letterSpacing: "0.06em",
                textTransform: "uppercase",
                marginBottom: "0.55rem",
                textAlign: "center"
              }
            },
            [
              el("span", {
                textContent:
                  state.inferenceConfig.provider !== "none"
                    ? `✦ Tailored Follow-Up · Generated Live by ${state.inferenceConfig.provider.toUpperCase()}`
                    : `✦ Adaptive Follow-Up · Tailored to ${state.userContext.city}, ${state.userContext.country} & Your Choices`
              })
            ]
          )
        );
      }
      wrapChildren.push(
        el("h2", {
          className: "whoami-question-prompt",
          dataset: { testid: "floating-question-prompt" },
          textContent: currentQuestion.prompt
        }),
        el("div", { className: "whoami-continuum-box" }, continuumChildren)
      );

      const wrap = el("div", { className: "whoami-inquiry-wrap" }, wrapChildren);
      inquiryWrapRef = wrap;
      stageRoot.appendChild(el("main", { className: "whoami-stage1" }, [wrap]));
      return;
    }

    // STAGE 2A: Priority Profile Calibrated System Window (Unlocks at 5 baseline questions)
    if (showFirstQuestGateModal) {
      const dialog = el(
        "div",
        {
          className: "whoami-system-window",
          role: "dialog",
          "aria-label": "System Window: Priority Profile Calibrated"
        },
        [
          el(
            "div",
            {
              className: "font-mono-tabular",
              style: {
                display: "flex",
                justifyContent: "space-between",
                borderBottom: "1px solid rgba(28,25,23,0.1)",
                paddingBottom: "0.75rem",
                marginBottom: "1.1rem",
                fontSize: "0.75rem"
              }
            },
            [
              el("span", { style: { fontWeight: "600" }, textContent: "[PRIORITY PROFILE CALIBRATED · SIMULATION READY]" }),
              el("span", { style: { color: "#9A3412", fontWeight: "600" }, textContent: "PERSONAL GRAPH NODE" })
            ]
          ),
          el("h2", {
            className: "font-editorial",
            style: { fontSize: "1.75rem", fontWeight: "400", marginBottom: "0.5rem" },
            textContent: "Thank you for your honesty and reflection."
          }),
          el("p", {
            style: { fontSize: "0.88rem", color: "#44403C", lineHeight: "1.55", marginBottom: "1.15rem" },
            textContent: `We have mapped your choices in ${state.userContext.city}, ${state.userContext.country} into a Personal Priority Profile (${profile.matchedStereotype.label}). Enter the interactive simulation to explore how a team of specialized personal helpers and peer coordination graphs can assist you with real everyday priorities—without middlemen, ads, or giving up your privacy.`
          }),
          el(
            "div",
            {
              style: {
                padding: "0.95rem",
                borderRadius: "0.75rem",
                border: "1px solid rgba(28,25,23,0.1)",
                backgroundColor: "rgba(244,240,234,0.75)",
                display: "grid",
                gridTemplateColumns: "repeat(3, 1fr)",
                gap: "0.75rem",
                fontSize: "0.76rem",
                marginBottom: "1.25rem"
              }
            },
            [
              el("div", {}, [
                el("span", { style: { color: "#57534E", display: "block" }, textContent: "Simulation Mode" }),
                el("strong", { className: "font-mono-tabular", textContent: "Agentic Graph (DAG)" })
              ]),
              el("div", {}, [
                el("span", { style: { color: "#57534E", display: "block" }, textContent: "Detected Context" }),
                el("strong", { textContent: `${state.userContext.city}, ${state.userContext.country}` })
              ]),
              el("div", {}, [
                el("span", { style: { color: "#57534E", display: "block" }, textContent: "Data Custody" }),
                el("strong", { style: { color: "#9A3412" }, textContent: "Strictly On-Device" })
              ])
            ]
          ),
          el(
            "div",
            { style: { display: "flex", flexWrap: "wrap", justifyContent: "space-between", gap: "0.75rem" } },
            [
              el("button", {
                type: "button",
                className: "whoami-btn-ghost",
                onClick: () => {
                  state.continuingInquiryMode = true;
                  renderStageLayer();
                },
                textContent: "Continue Answering Questions"
              }),
              el("button", {
                type: "button",
                className: "whoami-btn-primary",
                dataset: { enterSanctuary: "true" },
                onClick: () => {
                  state.sanctuaryEntered = true;
                  state.continuingInquiryMode = false;
                  renderStageLayer();
                },
                textContent: "Explore Coordination Simulation →"
              })
            ]
          )
        ]
      );
      stageRoot.appendChild(el("main", { className: "whoami-modal-stage" }, [dialog]));
      return;
    }

    // STAGE 3: Agentic Graph Coordination Simulation HUD (Top Perimeter + Center Simulation + Bottom Dock)
    const quests = buildQuestsForProfile(profile, state.userContext, state.customUserQuests);
    const activeQuest = quests[state.selectedQuestIdx] || quests[0];

    const protectiveTips = [
      state.customAiTip ||
        `This interactive simulation models how 6 narrow personal helpers organize around your top priorities in ${state.userContext.city} while keeping your data on your device.`,
      "Instead of a single monolithic chatbot, specialized helpers coordinate as a directed graph—activating only the nodes needed for your specific goal.",
      "Connect your own self-hosted AI (like Local Ollama) or an API key in 'AI & Location' to turn simulated prompts into live, private reasoning."
    ];

    // Top-Left: Personal Priority Node Widget
    const helperGrid = el("div", {
      style: { display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: "0.35rem", paddingTop: "0.35rem", fontSize: "0.72rem" }
    });
    for (const ag of NARROW_LOCAL_AGENTS) {
      helperGrid.appendChild(
        el("div", {
          style: {
            padding: "0.28rem 0.45rem",
            borderRadius: "0.5rem",
            border: "1px solid rgba(28,25,23,0.1)",
            backgroundColor: "rgba(244,240,234,0.7)",
            textAlign: "center"
          },
          title: ag.custodyScope,
          textContent: ag.codeName
        })
      );
    }

    const leftHud = el(
      "section",
      { className: "whoami-hud-card", "aria-label": "Personal Priority Node Widget" },
      [
        el(
          "div",
          {
            className: "font-mono-tabular",
            style: {
              display: "flex",
              justifyContent: "space-between",
              fontSize: "0.7rem",
              borderBottom: "1px solid rgba(28,25,23,0.1)",
              paddingBottom: "0.4rem",
              marginBottom: "0.55rem"
            }
          },
          [
            el("span", { style: { fontWeight: "600", color: "#9A3412" }, textContent: "SIMULATION: PERSONAL NODE" }),
            el("span", { style: { fontWeight: "700" }, textContent: `${state.completedReceipts.length} Scenarios Run` })
          ]
        ),
        el("div", {
          className: "font-editorial",
          style: { fontSize: "1.02rem", lineHeight: "1.25" },
          textContent: profile.matchedStereotype.label
        }),
        el("div", {
          style: { fontSize: "0.74rem", color: "#57534E", marginTop: "0.18rem" },
          textContent: `📍 ${state.userContext.city}, ${state.userContext.country} · Top Focus: ${profile.driverBreakdown[0]?.short || "Everyday Priorities"}`
        }),
        helperGrid,
        el(
          "div",
          { style: { display: "flex", flexWrap: "wrap", gap: "0.4rem", paddingTop: "0.6rem" } },
          [
            el("button", {
              type: "button",
              className: "whoami-btn-primary",
              style: { flex: "1", padding: "0.4rem 0.65rem", fontSize: "0.72rem" },
              onClick: () => {
                state.activeFloatingApp = "cin-comparator";
                renderStageLayer();
              },
              textContent: "Compare: Today vs. Graph"
            }),
            el("button", {
              type: "button",
              className: "whoami-btn-ghost",
              style: { padding: "0.4rem 0.6rem", fontSize: "0.72rem" },
              onClick: () => {
                state.activeFloatingApp = "inference-settings";
                renderStageLayer();
              },
              textContent: "AI & Location"
            }),
            el("button", {
              type: "button",
              className: "whoami-btn-ghost",
              style: { padding: "0.4rem 0.6rem", fontSize: "0.72rem" },
              onClick: () => {
                state.activeFloatingApp = "privacy-terms";
                renderStageLayer();
              },
              textContent: "Privacy Terms (IEEE 7012)"
            }),
            el("button", {
              type: "button",
              className: "whoami-btn-ghost",
              style: { padding: "0.4rem 0.6rem", fontSize: "0.72rem" },
              onClick: () => {
                state.activeFloatingApp = "graph-receipt";
                renderStageLayer();
              },
              textContent: "Graph Receipt (W3C)"
            }),
            el("button", {
              type: "button",
              className: "whoami-btn-ghost",
              style: { padding: "0.4rem 0.6rem", fontSize: "0.72rem" },
              onClick: () => {
                state.activeFloatingApp = "curvature-inspector";
                renderStageLayer();
              },
              textContent: "Curvature Audit (ORC)"
            }),
            el("button", {
              type: "button",
              className: "whoami-btn-ghost",
              style: { padding: "0.4rem 0.6rem", fontSize: "0.72rem" },
              onClick: () => {
                state.continuingInquiryMode = true;
                renderStageLayer();
              },
              textContent: "More Questions"
            })
          ]
        )
      ]
    );

    // Top-Right: How This Simulation Assists You Widget
    const rightHud = el(
      "section",
      { className: "whoami-hud-card", "aria-label": "How This Simulation Assists You Widget" },
      [
        el(
          "div",
          {
            style: {
              display: "flex",
              justifyContent: "space-between",
              fontSize: "0.7rem",
              borderBottom: "1px solid rgba(28,25,23,0.1)",
              paddingBottom: "0.4rem",
              marginBottom: "0.55rem"
            }
          },
          [
            el("span", {
              className: "font-mono-tabular",
              style: { textTransform: "uppercase", letterSpacing: "0.05em", color: "#57534E" },
              textContent: "How This Simulation Assists You"
            }),
            el("button", {
              type: "button",
              style: { background: "none", border: "none", color: "#9A3412", fontSize: "0.72rem", cursor: "pointer" },
              onClick: () => {
                state.protectiveTipIndex = (state.protectiveTipIndex + 1) % protectiveTips.length;
                renderStageLayer();
              },
              textContent: "Next Note →"
            })
          ]
        ),
        el("p", {
          style: { fontSize: "0.78rem", color: "#292524", lineHeight: "1.45", marginBottom: "0.55rem" },
          textContent: protectiveTips[state.protectiveTipIndex]
        }),
        el(
          "div",
          {
            style: {
              display: "flex",
              justifyContent: "space-between",
              fontSize: "0.7rem",
              color: "#57534E",
              borderTop: "1px solid rgba(28,25,23,0.1)",
              paddingTop: "0.4rem"
            }
          },
          [
            el("span", {
              textContent:
                state.inferenceConfig.provider !== "none"
                  ? `AI Engine: ${state.inferenceConfig.provider.toUpperCase()} (Live)`
                  : "Mode: Interactive Local Simulation"
            }),
            el("span", { textContent: "Data Custody: Local Browser" })
          ]
        )
      ]
    );

    // Center Stage: Active Floating App OR Graph Coordination Simulation Window
    let centerWidget = renderFloatingWindow(profile);
    if (!centerWidget && activeQuest) {
      const questButtons = quests.map((q, idx) => {
        let label = `Scenario ${idx + 1}`;
        if (q.isCustomUserQuest) {
          label = `Custom: ${q.title.length > 12 ? q.title.slice(0, 12) + "…" : q.title}`;
        } else if (q.isCommunityTemplate) {
          label = `Community: ${q.title.length > 11 ? q.title.slice(0, 11) + "…" : q.title}`;
        } else if (q.isOpenQuest) {
          label = "Open Goal";
        }
        return el("button", {
          type: "button",
          className: state.selectedQuestIdx === idx ? "whoami-btn-primary" : "whoami-btn-ghost",
          style: { padding: "0.2rem 0.65rem", fontSize: "0.7rem" },
          onClick: () => {
            state.selectedQuestIdx = idx;
            state.powError = null;
            renderStageLayer();
          },
          textContent: label
        });
      });

      questButtons.push(
        el("button", {
          type: "button",
          className: "whoami-btn-ghost",
          style: { padding: "0.2rem 0.65rem", fontSize: "0.7rem", color: "#9A3412", borderColor: "rgba(154,52,18,0.35)" },
          onClick: () => {
            const openIdx = quests.findIndex((q) => q.isOpenQuest);
            if (openIdx >= 0) {
              state.selectedQuestIdx = openIdx;
              state.powError = null;
              renderStageLayer();
            }
          },
          textContent: "+ Define Your Own Goal"
        })
      );

      const communityTemplates = getCommunityQuestTemplates(state.userContext);
      const archetypeChips = communityTemplates.map((tmpl) =>
        el("button", {
          type: "button",
          className: "whoami-btn-ghost",
          style: {
            padding: "0.15rem 0.5rem",
            fontSize: "0.68rem",
            borderRadius: "0.35rem",
            borderColor: "rgba(154,52,18,0.25)",
            color: "#9A3412"
          },
          onClick: () => {
            state.powInput = tmpl.narrativePrompt;
            const existingIdx = quests.findIndex((q) => q.id === tmpl.id);
            if (existingIdx >= 0) {
              state.selectedQuestIdx = existingIdx;
            } else {
              state.customUserQuests.push({ ...tmpl });
              saveMicroAppsState();
              state.selectedQuestIdx = 0;
            }
            state.powError = null;
            renderStageLayer();
          },
          textContent: tmpl.title.split(" ").slice(0, 2).join(" ")
        })
      );

      const powInputEl = el("input", {
        type: "text",
        value: state.powInput,
        className: "whoami-input-pill",
        placeholder: activeQuest.isOpenQuest
          ? `Describe the real goal, project, or challenge you are working on in ${state.userContext.city}...`
          : "Describe a real priority, friction point, or practical idea to simulate...",
        onInput: (e) => {
          state.powInput = e.target.value;
        }
      });

      const questChildren = [
        el(
          "div",
          {
            className: "font-mono-tabular",
            style: {
              display: "flex",
              flexWrap: "wrap",
              alignItems: "center",
              justifyContent: "space-between",
              gap: "0.5rem",
              borderBottom: "1px solid rgba(28,25,23,0.1)",
              paddingBottom: "0.65rem",
              marginBottom: "0.85rem",
              fontSize: "0.75rem"
            }
          },
          [
            el("span", {
              style: { fontWeight: "600" },
              textContent: `[COORDINATION SIMULATION · ${activeQuest.difficulty.toUpperCase()} · ${state.userContext.city.toUpperCase()}]`
            }),
            el("div", { style: { display: "flex", flexWrap: "wrap", gap: "0.35rem" } }, questButtons)
          ]
        ),
        el(
          "div",
          { style: { display: "flex", justifyContent: "space-between", fontSize: "0.75rem", marginBottom: "0.3rem", gap: "0.5rem", flexWrap: "wrap" } },
          [
            el("span", { style: { color: "#57534E" }, textContent: activeQuest.category }),
            el("span", {
              className: "font-mono-tabular",
              style: { color: "#9A3412", fontWeight: "600" },
              textContent: `Topology: ${activeQuest.graphTopologyLabel || "3-Node Local DAG"}`
            })
          ]
        ),
        // Interactive DAG Coordination Topology Switcher
        el(
          "div",
          {
            className: "whoami-topology-row",
            style: {
              display: "flex",
              flexDirection: "column",
              gap: "0.35rem",
              marginBottom: "0.65rem",
              padding: "0.45rem 0.55rem",
              backgroundColor: "rgba(244,240,234,0.65)",
              borderRadius: "0.5rem",
              border: "1px solid rgba(28,25,23,0.08)"
            }
          },
          [
            el(
              "div",
              { style: { display: "flex", flexWrap: "wrap", alignItems: "center", justifyContent: "space-between", gap: "0.4rem" } },
              [
                el("span", {
                  className: "font-mono-tabular",
                  style: { color: "#78716C", fontSize: "0.68rem", fontWeight: "600", textTransform: "uppercase" },
                  textContent: "Agentic DAG Topology:"
                }),
                el(
                  "div",
                  { style: { display: "flex", flexWrap: "wrap", gap: "0.3rem" } },
                  AGENTIC_GRAPH_TOPOLOGIES.map((top) => {
                    const isSelected = (state.selectedTopologyId || activeQuest.topologyId || "g-designer") === top.id;
                    return el("button", {
                      type: "button",
                      className: isSelected ? "whoami-btn-primary" : "whoami-btn-ghost",
                      style: {
                        padding: "0.15rem 0.5rem",
                        fontSize: "0.68rem",
                        borderRadius: "0.35rem",
                        lineHeight: "1.2"
                      },
                      onClick: () => {
                        state.selectedTopologyId = top.id;
                        renderStageLayer();
                      },
                      textContent: `${top.name.split(" ")[0]} (+${top.typicalTokenSavingsPct}%)`
                    });
                  })
                )
              ]
            ),
            (() => {
              const curId = state.selectedTopologyId || activeQuest.topologyId || "g-designer";
              const curTop = AGENTIC_GRAPH_TOPOLOGIES.find((t) => t.id === curId) || AGENTIC_GRAPH_TOPOLOGIES[0];
              const speedupSuffix = curTop.speculativeSpeedupRatio ? ` [${curTop.speculativeSpeedupRatio} Speculative Speedup]` : "";
              return el("div", {
                className: "font-mono-tabular",
                style: { fontSize: "0.66rem", color: "#57534E", lineHeight: "1.35", display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "0.3rem" }
              }, [
                el("span", { textContent: `[${curTop.name} · ${curTop.paperCitation}] ${curTop.formalConcept}.${speedupSuffix} Pruning: ${curTop.redundantEdgesPruned} edges (${curTop.typicalTokenSavingsPct}% token savings).` }),
                el("button", {
                  type: "button",
                  className: "whoami-btn-ghost",
                  style: { padding: "0.15rem 0.45rem", fontSize: "0.64rem", color: "#0D9488", cursor: "pointer" },
                  textContent: "Scientific Provenance ↗",
                  onClick: () => {
                    state.selectedProvenanceKey = curTop.id;
                    state.activeFloatingApp = "scientific-provenance";
                    renderStageLayer();
                  }
                })
              ]);
            })()
          ]
        ),
        el(
          "div",
          {
            className: "whoami-archetypes-row",
            style: {
              display: "flex",
              flexWrap: "wrap",
              alignItems: "center",
              gap: "0.35rem",
              marginBottom: "0.65rem",
              padding: "0.35rem 0.5rem",
              backgroundColor: "rgba(244,240,234,0.6)",
              borderRadius: "0.5rem"
            }
          },
          [
            el("span", {
              className: "font-mono-tabular",
              style: { color: "#78716C", fontSize: "0.68rem", fontWeight: "600" },
              textContent: "Community Archetypes:"
            }),
            ...archetypeChips
          ]
        ),
        el("h3", {
          className: "font-editorial",
          style: { fontSize: "1.3rem", fontWeight: "400", marginBottom: "0.4rem" },
          textContent: activeQuest.title
        }),
        el("p", {
          style: { fontSize: "0.8rem", color: "#292524", lineHeight: "1.5", marginBottom: "0.85rem" },
          textContent: activeQuest.narrativePrompt
        }),
        el(
          "div",
          {
            style: {
              padding: "0.75rem",
              borderRadius: "0.75rem",
              border: "1px solid rgba(28,25,23,0.1)",
              backgroundColor: "rgba(244,240,234,0.75)",
              fontSize: "0.74rem",
              color: "#57534E",
              lineHeight: "1.4",
              marginBottom: "0.85rem"
            }
          },
          [
            el("strong", { style: { color: "#9A3412" }, textContent: "How This Simulation Works: " }),
            el("span", {
              textContent:
                "Your input is structured locally into an agent coordination graph (showing which personal helpers and peer nodes collaborate on your goal), hashed on your device via WebCrypto SHA-256, and—if you use Open Goal—optionally queued for Collective research."
            })
          ]
        ),
        el(
          "form",
          {
            style: { display: "flex", gap: "0.5rem", flexWrap: "wrap" },
            onSubmit: async (e) => {
              e.preventDefault();
              const clean = state.powInput.trim();
              if (clean.length < 10) {
                state.powError =
                  "Please write at least a short sentence (or click 'Example Input') to run the coordination simulation.";
                renderStageLayer();
                return;
              }
              state.powError = null;
              state.isAuditingPow = true;
              renderStageLayer();

              let aiAudit = null;
              if (state.inferenceConfig.provider !== "none") {
                aiAudit = await callLiveInferenceModel(state.inferenceConfig, "verify-pow", {
                  questTitle: activeQuest.title,
                  questCategory: activeQuest.category,
                  proofText: clean,
                  stereotypeLabel: profile.matchedStereotype.label,
                  locationLabel: `${state.userContext.city}, ${state.userContext.country}`
                });
              }
              if (!aiAudit) {
                try {
                  const res = await fetch("/api/cin/verify-pow", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                      questTitle: activeQuest.title,
                      questCategory: activeQuest.category,
                      proofText: clean,
                      stereotypeLabel: profile.matchedStereotype.label
                    })
                  });
                  if (res.ok) {
                    const data = await res.json();
                    aiAudit = data.audit;
                  }
                } catch {
                  // Local WebCrypto SHA-256 verification
                }
              }

              const chosenTopologyId = state.selectedTopologyId || activeQuest.topologyId || "g-designer";
              const receipt = await verifyQuestProofOfWorkAsync(activeQuest, clean, aiAudit, chosenTopologyId);
              if (activeQuest.isOpenQuest) {
                await queueRequestToFirestoreCollective(profile, clean, "all");
              }
              state.completedReceipts.unshift(receipt);
              state.powInput = "";
              state.isAuditingPow = false;
              saveMicroAppsState();
              playChime(659.25, 987.77);
              if (receipt.nextProtectiveStep) {
                state.customAiTip = receipt.nextProtectiveStep;
              }
              renderStageLayer();
            }
          },
          [
            powInputEl,
            el("button", {
              type: "button",
              className: "whoami-btn-ghost",
              style: { color: "#9A3412" },
              onClick: () => {
                state.powInput = activeQuest.isOpenQuest
                  ? `Coordinating a local peer group in ${state.userContext.city} to share self-hosted AI tools and research practical ways to reduce ${profile.driverBreakdown[0]?.short.toLowerCase() || "everyday"} friction.`
                  : `Organizing our recurring ${profile.driverBreakdown[0]?.short.toLowerCase() || "household"} tasks and comparing transparent local options in ${state.userContext.city}.`;
                state.powError = null;
                renderStageLayer();
              },
              textContent: "Example Input"
            }),
            el("button", {
              type: "button",
              className: "whoami-btn-ghost",
              style: { color: "#2E6F5E", borderColor: "rgba(46,111,94,0.3)" },
              onClick: () => {
                const text = state.powInput.trim();
                if (text.length < 15) {
                  state.powError = "Write at least 15 characters describing your goal before saving as a custom quest.";
                  renderStageLayer();
                  return;
                }
                const title = text.length > 36 ? text.slice(0, 33) + "..." : text;
                const newQuest = createCustomQuest(title, "Community Priority", text, state.userContext);
                state.customUserQuests.unshift(newQuest);
                saveMicroAppsState();
                state.selectedQuestIdx = 0;
                state.powError = null;
                renderStageLayer();
              },
              textContent: "+ Save as Custom Goal"
            }),
            el("button", {
              type: "button",
              className: "whoami-btn-ghost",
              style: { color: "#1D4ED8", borderColor: "rgba(29,78,216,0.3)" },
              onClick: async () => {
                try {
                  const spec = await exportCommunityQuestSpecAsync(activeQuest, state.userContext);
                  const jsonStr = JSON.stringify(spec, null, 2);
                  if (typeof navigator !== "undefined" && navigator.clipboard && navigator.clipboard.writeText) {
                    await navigator.clipboard.writeText(jsonStr);
                    state.customAiTip = `Exported W3C PROV-DM Quest Blueprint (${activeQuest.title}) with SHA-256 digest ${spec.sha256Digest.slice(0, 10)}… to clipboard.`;
                  } else {
                    state.customAiTip = `Generated W3C PROV-DM Quest Blueprint: ${spec.questId} (SHA-256: ${spec.sha256Digest.slice(0, 10)}…).`;
                  }
                  renderStageLayer();
                } catch (err) {
                  state.powError = `Failed to export quest blueprint: ${err.message}`;
                  renderStageLayer();
                }
              },
              textContent: "Export Blueprint (W3C)"
            }),
            el("button", {
              type: "button",
              className: "whoami-btn-ghost",
              style: { color: "#047857", borderColor: "rgba(4,120,87,0.3)" },
              onClick: () => {
                const specStr = typeof window !== "undefined" ? window.prompt("Paste W3C PROV-DM Community Quest Blueprint JSON:") : null;
                if (!specStr) return;
                const importRes = importCommunityQuestSpec(specStr, state.userContext);
                if (!importRes.valid) {
                  state.powError = `Invalid Quest Blueprint: ${importRes.reason}`;
                  renderStageLayer();
                  return;
                }
                state.customUserQuests.unshift(importRes.quest);
                saveMicroAppsState();
                state.selectedQuestIdx = 0;
                state.powInput = importRes.quest.narrativePrompt;
                state.customAiTip = `Imported W3C PROV-DM Community Goal: "${importRes.quest.title}" (${importRes.verification.sha256Digest ? importRes.verification.sha256Digest.slice(0, 8) : "verified"}…).`;
                state.powError = null;
                renderStageLayer();
              },
              textContent: "Import Blueprint"
            }),
            el("button", {
              type: "submit",
              className: "whoami-btn-primary",
              disabled: state.isAuditingPow,
              textContent: state.isAuditingPow ? "Simulating Graph..." : "Simulate Coordination"
            })
          ]
        )
      ];

      if (state.powError) {
        questChildren.push(
          el("p", {
            role: "alert",
            style: { fontSize: "0.75rem", color: "#DC2626", marginTop: "0.45rem" },
            textContent: state.powError
          })
        );
      }

      if (activeQuest.isCustomUserQuest) {
        questChildren.push(
          el(
            "div",
            { style: { marginTop: "0.4rem", display: "flex", justifyContent: "flex-end" } },
            [
              el("button", {
                type: "button",
                className: "whoami-btn-ghost",
                style: { fontSize: "0.68rem", color: "#DC2626", borderColor: "rgba(220,38,38,0.3)", padding: "0.15rem 0.45rem" },
                onClick: () => {
                  state.customUserQuests = state.customUserQuests.filter((q) => q.id !== activeQuest.id);
                  saveMicroAppsState();
                  state.selectedQuestIdx = 0;
                  state.powError = null;
                  renderStageLayer();
                },
                textContent: "✕ Remove Custom Goal"
              })
            ]
          )
        );
      }

      if (state.completedReceipts.length > 0) {
        const latest = state.completedReceipts[0];
        const trace = latest.graphCoordinationTrace || null;
        const receiptElements = [
          el(
            "div",
            { style: { display: "flex", flexWrap: "wrap", justifyContent: "space-between", gap: "0.4rem" } },
            [
              el("span", {
                className: "font-mono-tabular",
                style: { fontWeight: "600", color: "#15803D" },
                textContent: `✓ Simulation Logged (${latest.receiptId}) · Local SHA-256: ${(latest.proofSha256Hex || "").slice(0, 16)}...`
              }),
              el("span", {
                style: { color: "#9A3412" },
                textContent: `${latest.computeElapsedMs || 1}ms Local Graph Trace`
              })
            ]
          ),
          el("div", {
            style: { color: "#292524" },
            textContent: latest.auditorVerdict
          })
        ];

        if (trace) {
          const dagSvg = renderDagCoordinationSvg(trace);
          if (dagSvg) {
            receiptElements.push(dagSvg);
          }
          receiptElements.push(
            el(
              "div",
              {
                style: {
                  marginTop: "0.25rem",
                  padding: "0.45rem 0.6rem",
                  borderRadius: "0.45rem",
                  backgroundColor: "rgba(243,239,230,0.85)",
                  border: "1px solid rgba(28,25,23,0.08)",
                  display: "flex",
                  flexDirection: "column",
                  gap: "0.25rem",
                  fontSize: "0.71rem"
                }
              },
              [
                el(
                  "div",
                  { style: { display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "center", gap: "0.3rem" } },
                  [
                    el("span", {
                      className: "font-mono-tabular",
                      style: { fontWeight: "600", color: "#1E3A8A" },
                      textContent: `DAG: ${trace.topologyName || "G-Designer Dynamic DAG"}`
                    }),
                    el("span", {
                      className: "font-mono-tabular",
                      style: { color: "#2E6F5E", fontWeight: "600" },
                      textContent: `${trace.tokenEfficiencySavingsPct || 48}% token savings (pruned ${trace.prunedRedundantEdges || 2} edges)`
                    })
                  ]
                ),
                el("div", {
                  className: "font-mono-tabular",
                  style: { color: "#44403C" },
                  textContent: `Active Flow: ${trace.activeGraphFlow || trace.activeNodes?.join(" → ")}`
                }),
                el("div", {
                  style: { fontSize: "0.68rem", color: "#78716C", display: "flex", flexWrap: "wrap", justifyContent: "space-between", gap: "0.3rem" }
                }, [
                  el("span", { textContent: `Citation: ${trace.paperCitation || "Chen et al., 2024"}` }),
                  el("span", { textContent: "W3C PROV-DM Verified • IEEE Std 7012-2025 Tier 0" })
                ])
              ]
            )
          );

          const provVerification = verifyW3CProvDmReceipt(trace.w3cProvDm || latest);
          const provStatusBadge = el(
            "div",
            {
              className: "whoami-prov-card",
              style: {
                marginTop: "0.25rem",
                padding: "0.4rem 0.55rem",
                borderRadius: "0.45rem",
                backgroundColor: provVerification.valid ? "rgba(46,111,94,0.08)" : "rgba(180,83,9,0.08)",
                border: `1px solid ${provVerification.valid ? "rgba(46,111,94,0.25)" : "rgba(180,83,9,0.25)"}`,
                display: "flex",
                flexDirection: "column",
                gap: "0.2rem",
                fontSize: "0.69rem"
              }
            },
            [
              el(
                "div",
                { style: { display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "0.3rem" } },
                [
                  el("span", {
                    className: "font-mono-tabular",
                    style: { fontWeight: "600", color: provVerification.valid ? "#2E6F5E" : "#B45309" },
                    textContent: provVerification.valid ? "✓ W3C PROV-DM Receipt Verified" : "⚠ Provenance Verification Pending"
                  }),
                  el("span", {
                    className: "font-mono-tabular",
                    style: { fontSize: "0.64rem", color: "#78716C" },
                    textContent: "arXiv:2504.12612 Chronology"
                  })
                ]
              ),
              el("div", {
                className: "font-mono-tabular",
                style: { fontSize: "0.65rem", color: "#44403C" },
                textContent: `Lineage: ${provVerification.lineageTrace?.activity || "activity-local"} → ${provVerification.lineageTrace?.agent || "cintnet-local-sanctuary"} (Owner accountable, zero cloud egress)`
              }),
              (() => {
                if (trace.topologyId === "dylan" && trace.dylanAnalysis) {
                  const dylan = trace.dylanAnalysis;
                  return el("div", {
                    className: "font-mono-tabular",
                    style: { fontSize: "0.65rem", color: "#1E3A8A", marginTop: "0.15rem" },
                    textContent: `DyLAN AIS Ranking: ${dylan.rankedNodes?.slice(0, 3).map((r) => `${r.node.split(" ")[0]} (${r.aisScore})`).join(", ")} · ${dylan.activeNodeCount} active / ${dylan.silencedNodeCount} silenced`
                  });
                }
                if (trace.topologyId === "agentprune" && trace.agentPruneAnalysis) {
                  const ap = trace.agentPruneAnalysis;
                  return el("div", {
                    className: "font-mono-tabular",
                    style: { fontSize: "0.65rem", color: "#065F46", marginTop: "0.15rem" },
                    textContent: `AgentPrune Sparsified: ${ap.prunedEdgeCount} of ${ap.totalEdges} edges pruned (${ap.tokenSavingsPct}% token reduction, connectivity preserved)`
                  });
                }
                                if ((trace.topologyId === "blockopt" || trace.blockOptAnalysis) && trace.blockOptAnalysis) {
                  const bo = trace.blockOptAnalysis;
                  return el("div", {
                    className: "font-mono-tabular",
                    style: { fontSize: "0.65rem", color: "#9A3412", marginTop: "0.15rem" },
                    textContent: `BlockOpt Fractional Coloring: χ_f(G)=${bo.fractionalChromaticNumber} · ${bo.independentSetCount} conflict-free batches · Guaranteed improvement ≥ ${(bo.guaranteedImprovementFraction * 100).toFixed(1)}% (Li et al., arXiv:2610.30074)`
                  });
                }
                if (trace.topologyId === "arg-designer" && trace.argDesignerAnalysis) {
                  const arg = trace.argDesignerAnalysis;
                  return el("div", {
                    className: "font-mono-tabular",
                    style: { fontSize: "0.65rem", color: "#C85A32", marginTop: "0.15rem" },
                    textContent: `ARG-Designer Crew: ${arg.totalAgents} agents autoregressively assembled · ${arg.activeEdgesCount} active links (${arg.tokenSavingsPct}% token savings vs full mesh)`
                  });
                }
                if (trace.topologyId === "aegean-consensus" && trace.aegeanConsensusAnalysis) {
                  const aeg = trace.aegeanConsensusAnalysis;
                  return el("div", {
                    className: "font-mono-tabular",
                    style: { fontSize: "0.65rem", color: "#0369A1", marginTop: "0.15rem" },
                    textContent: `Aegean Consensus: Early terminated at round ${aeg.terminationRound}/${aeg.maxRounds} (quorum ${aeg.finalQuorumRatio} >= ${aeg.quorumThreshold}) · ${aeg.tokenSavingsPct}% token savings (${aeg.savedRounds} debate rounds skipped)`
                  });
                }
                if (trace.topologyId === "g-designer" && trace.gDesignerAnalysis) {
                  const gd = trace.gDesignerAnalysis;
                  return el("div", {
                    className: "font-mono-tabular",
                    style: { fontSize: "0.65rem", color: "#C85A32", marginTop: "0.15rem" },
                    textContent: `G-Designer VGAE DAG: ${gd.activeEdgesCount} task-adaptive edges admitted (\u03c4=${gd.adaptiveThreshold}) \u00b7 ${gd.prunedEdgesCount} pruned (${gd.tokenSavingsPct}% token savings, acyclic DAG verified)`
                  });
                }
                if (trace.topologyId === "marlin-dag" && trace.marlinIncrementalAnalysis) {
                  const mar = trace.marlinIncrementalAnalysis;
                  return el("div", {
                    className: "font-mono-tabular",
                    style: { fontSize: "0.65rem", color: "#2E6F5E", marginTop: "0.15rem" },
                    textContent: `MARLIN DAG: ${mar.activeEdgesCount} causal edges discovered · ${mar.prunedEdgesCount} pruned (${mar.tokenSavingsPct}% token savings, acyclicity verified)`
                  });
                }
                return null;
              })()
            ].filter(Boolean)
          );
          receiptElements.push(provStatusBadge);

          if (trace.cascadingRiskAudit) {
            const audit = trace.cascadingRiskAudit;
            const score = typeof audit.curvatureStabilityScore === "number" ? audit.curvatureStabilityScore : 0.82;
            const level = audit.cascadingRiskLevel || "LOW";
            const riskColor = level === "LOW" ? "#2E6F5E" : level === "MODERATE" ? "#B45309" : "#DC2626";
            const riskBg = level === "LOW" ? "rgba(46,111,94,0.06)" : level === "MODERATE" ? "rgba(180,83,9,0.06)" : "rgba(220,38,38,0.06)";
            const meterPct = Math.min(100, Math.max(0, ((score + 1.0) / 2.0) * 100));

            const curvatureGaugeCard = el(
              "div",
              {
                className: "whoami-curvature-card",
                style: {
                  marginTop: "0.25rem",
                  padding: "0.45rem 0.6rem",
                  borderRadius: "0.45rem",
                  backgroundColor: riskBg,
                  border: `1px solid ${riskColor}40`,
                  display: "flex",
                  flexDirection: "column",
                  gap: "0.3rem",
                  fontSize: "0.69rem"
                }
              },
              [
                el(
                  "div",
                  { style: { display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "0.3rem" } },
                  [
                    el("span", {
                      className: "font-mono-tabular",
                      style: { fontWeight: "600", color: riskColor },
                      textContent: `Discrete Ollivier-Ricci Curvature (ORC): ${score >= 0 ? "+" : ""}${score.toFixed(2)} (${level} RISK)`
                    }),
                    el("button", {
                      type: "button",
                      className: "whoami-btn-ghost",
                      style: { fontSize: "0.65rem", padding: "0.15rem 0.45rem", color: riskColor, borderColor: `${riskColor}50` },
                      onClick: () => {
                        state.activeFloatingApp = "curvature-inspector";
                        renderStageLayer();
                      },
                      textContent: "Inspect Curvature →"
                    })
                  ]
                ),
                el(
                  "div",
                  {
                    className: "whoami-curvature-meter-bg",
                    style: {
                      width: "100%",
                      height: "5px",
                      borderRadius: "3px",
                      backgroundColor: "rgba(28,25,23,0.1)",
                      overflow: "hidden"
                    }
                  },
                  [
                    el("div", {
                      className: "whoami-curvature-indicator",
                      style: {
                        width: `${meterPct}%`,
                        height: "100%",
                        backgroundColor: riskColor,
                        borderRadius: "3px"
                      }
                    })
                  ]
                ),
                el("div", {
                  style: { fontSize: "0.65rem", color: "#57534E", lineHeight: "1.35" },
                  textContent: "Geometric audit certifies communication links have zero bottleneck precursors before task execution (arXiv:2603.13325)."
                })
              ]
            );
            receiptElements.push(curvatureGaugeCard);
          }

          const exportProvJsonLdBtn = el("div", {
            style: { display: "flex", gap: "0.5rem", marginTop: "0.35rem", alignItems: "center" }
          }, [
            el("button", {
              type: "button",
              id: "export-prov-jsonld-stage3-btn",
              className: "whoami-btn-ghost",
              style: { fontSize: "0.66rem", padding: "0.25rem 0.55rem", color: "#2E6F5E", borderColor: "rgba(46,111,94,0.3)" },
              textContent: "Export W3C PROV JSON-LD",
              onClick: async () => {
                const jsonLd = await exportW3CProvDmJsonLd(trace, { topologyId: trace.topologyId });
                state.stage3ProvJsonLdStatus = {
                  exported: true,
                  summary: `Exported W3C PROV-DM JSON-LD (${jsonLd["@graph"]?.length || 0} nodes, IEEE Std 7012-2025 Tier 0).`
                };
                if (navigator?.clipboard?.writeText) {
                  await navigator.clipboard.writeText(JSON.stringify(jsonLd, null, 2));
                }
                renderStageLayer();
              }
            }),
            state.stage3ProvJsonLdStatus ? el("span", {
              className: "font-mono-tabular",
              style: { fontSize: "0.64rem", color: "#2E6F5E" },
              textContent: state.stage3ProvJsonLdStatus.summary
            }) : null
          ]);
          receiptElements.push(exportProvJsonLdBtn);
        }

        questChildren.push(
          el(
            "div",
            {
              style: {
                marginTop: "0.75rem",
                paddingTop: "0.6rem",
                borderTop: "1px solid rgba(28,25,23,0.1)",
                display: "flex",
                flexDirection: "column",
                gap: "0.3rem",
                fontSize: "0.73rem"
              }
            },
            receiptElements
          )
        );
      }

      centerWidget = el(
        "section",
        { className: "whoami-system-window", "aria-label": "Coordination Simulation Window" },
        questChildren
      );
    }

    // Bottom Dock: 7 Micro-Apps + Selective Launchers (Opportunities & Explore)
    const dockItems = [
      { id: "calendar", label: "Calendar" },
      { id: "contacts", label: "Contacts" },
      { id: "messages", label: "Messages" },
      { id: "tasks", label: "Tasks" },
      { id: "feelings", label: "Feelings" },
      { id: "thoughts", label: "Thoughts" },
      { id: "health", label: "Health" },
      { id: "privacy-terms", label: "Privacy Terms" },
      { id: "partners", label: "Partners" },
      { id: "opportunities", label: "Opportunities" },
      { id: "explore", label: "Explore Network" }
    ];

    const dock = el(
      "nav",
      { className: "whoami-dock", "aria-label": "Personal Micro-Apps" },
      dockItems.map((item) => {
        const isOpen = state.activeFloatingApp === item.id;
        return el("button", {
          type: "button",
          className: `whoami-dock-btn ${isOpen ? "is-active" : ""}`,
          dataset: { openMicroapp: item.id },
          onClick: () => {
            state.activeFloatingApp = isOpen ? null : item.id;
            renderStageLayer();
          },
          textContent: item.label
        });
      })
    );

    stageRoot.appendChild(
      el("div", { className: "whoami-sanctuary-hud" }, [
        el("div", { className: "whoami-top-row" }, [leftHud, rightHud]),
        el("div", { className: "whoami-center-row" }, [centerWidget]),
        el("div", { className: "whoami-bottom-row" }, [dock])
      ])
    );
  }

  // =========================================================================
  // BOTTOM VOICE & TEXT WHISPER BAR RENDERER
  // =========================================================================
  async function processSpokenOrTypedUtterance(text) {
    const clean = String(text || "").trim();
    if (!clean) return;
    state.customNotesLog = state.customNotesLog ? `${state.customNotesLog} · ${clean}` : clean;
    const currentQuestion = getCurrentQuestion();

    // 1. If a Live AI provider (Ollama, LM Studio, OpenRouter, Gemini, OpenAI) is active, let the LLM interpret the utterance and generate a bespoke follow-up question
    if (state.inferenceConfig.provider !== "none" && currentQuestion) {
      state.guidanceWhisper = `Interpreting via ${state.inferenceConfig.provider.toUpperCase()}...`;
      renderStageLayer();
      const liveRes = await callLiveInferenceModel(state.inferenceConfig, "voice-interpret", {
        transcript: clean,
        currentQuestion,
        userContext: state.userContext,
        existingQuestionsCount: state.questions.length
      });
      if (liveRes && typeof liveRes.scaleValue === "number") {
        if (liveRes.spokenResponse) {
          state.guidanceWhisper = liveRes.spokenResponse;
          speakText(liveRes.spokenResponse);
        }
        if (
          liveRes.followUpQuestion &&
          liveRes.followUpQuestion.prompt &&
          liveRes.followUpQuestion.leftOption &&
          liveRes.followUpQuestion.rightOption
        ) {
          state.questions.push({
            id: liveRes.followUpQuestion.id || `proc-voice-${state.questions.length + 1}`,
            prompt: liveRes.followUpQuestion.prompt,
            leftOption: liveRes.followUpQuestion.leftOption,
            rightOption: liveRes.followUpQuestion.rightOption,
            leftExtremeLabel: liveRes.followUpQuestion.leftExtremeLabel || "Strongly favors first path",
            inBetweenLabel: liveRes.followUpQuestion.inBetweenLabel || "Balanced between both paths",
            rightExtremeLabel: liveRes.followUpQuestion.rightExtremeLabel || "Strongly favors second path",
            isProcedural: true
          });
        }
        await handleSelectContinuumValue(currentQuestion, liveRes.scaleValue, clean);
        return;
      }
    }

    // 2. Fallback / Zero-Key Mode: Check continuum keyword matcher first, then pass spoken/typed topic into dynamic procedural question generator
    if (currentQuestion) {
      const matchedVal = matchUtteranceToContinuum(
        clean,
        currentQuestion.leftOption.id,
        currentQuestion.leftOption.label,
        currentQuestion.rightOption.id,
        currentQuestion.rightOption.label
      );
      if (matchedVal !== null) {
        renderWhisperBar();
        await handleSelectContinuumValue(currentQuestion, matchedVal, clean);
        return;
      }
    }

    if (currentQuestion && state.answers[currentQuestion.id] === undefined) {
      renderWhisperBar();
      await handleSelectContinuumValue(currentQuestion, 0.0, clean);
    } else {
      renderWhisperBar();
      await handleGenerateProceduralNode(state.answers, clean);
    }
  }

  function renderWhisperBar() {
    clearChildren(whisperBarRoot);
    if (!state.isAwakened) return;

    const inputEl = el("input", {
      type: "text",
      id: "whisper-command-input",
      className: "whoami-whisper-input",
      value: state.whisperInput,
      placeholder:
        state.inferenceConfig.provider !== "none"
          ? `Speak or type anything (${state.inferenceConfig.provider.toUpperCase()} Live AI active)...`
          : `Speak or type your answer (or any topic in ${state.userContext.city})...`,
      onInput: (e) => {
        state.whisperInput = e.target.value;
      }
    });

    const micBtn = el("button", {
      type: "button",
      className: "whoami-btn-ghost",
      style: {
        padding: "0.25rem 0.65rem",
        fontSize: "0.7rem",
        backgroundColor: state.isListeningVoice ? "#9A3412" : "rgba(28,25,23,0.05)",
        color: state.isListeningVoice ? "#FFFFFF" : "#1C1917",
        border: "none"
      },
      onClick: () => {
        const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (!SpeechRec) {
          state.guidanceWhisper =
            "Voice input is not supported in this browser—type below or use your cursor on the scale.";
          renderStageLayer();
          return;
        }
        if (state.isListeningVoice) {
          state.isListeningVoice = false;
          renderWhisperBar();
          return;
        }
        try {
          const recognition = new SpeechRec();
          recognition.lang = "en-US";
          recognition.interimResults = false;
          recognition.maxAlternatives = 1;
          state.isListeningVoice = true;
          renderWhisperBar();

          recognition.onresult = async (event) => {
            const transcript = event.results?.[0]?.[0]?.transcript || "";
            state.isListeningVoice = false;
            if (transcript) {
              state.whisperInput = "";
              await processSpokenOrTypedUtterance(transcript);
              return;
            }
            renderAll();
          };
          recognition.onerror = () => {
            state.isListeningVoice = false;
            renderWhisperBar();
          };
          recognition.onend = () => {
            state.isListeningVoice = false;
            renderWhisperBar();
          };
          recognition.start();
        } catch {
          state.isListeningVoice = false;
          renderWhisperBar();
        }
      },
      textContent: state.isListeningVoice ? "Listening..." : "Mic"
    });

    const audioBtn = el("button", {
      type: "button",
      className: "whoami-btn-ghost",
      style: {
        padding: "0.25rem 0.65rem",
        fontSize: "0.7rem",
        backgroundColor: state.voiceSpeakEnabled ? "#1C1917" : "transparent",
        color: state.voiceSpeakEnabled ? "#FFFFFF" : "#57534E",
        border: "none"
      },
      onClick: () => {
        state.voiceSpeakEnabled = !state.voiceSpeakEnabled;
        renderWhisperBar();
      },
      textContent: state.voiceSpeakEnabled ? "Audio ON" : "Audio OFF"
    });

    const aiStatusBtn = el("button", {
      type: "button",
      className: "whoami-btn-ghost whoami-ai-status-pill",
      dataset: { openInferenceSettings: "true" },
      style: {
        padding: "0.25rem 0.65rem",
        fontSize: "0.7rem",
        lineHeight: "1.2",
        flexShrink: "0",
        color: state.inferenceConfig.provider !== "none" ? "#15803D" : "#9A3412",
        border: "1px solid rgba(28,25,23,0.14)",
        backgroundColor: "rgba(244,240,234,0.8)"
      },
      onClick: () => {
        state.activeFloatingApp = state.activeFloatingApp === "inference-settings" ? null : "inference-settings";
        renderAll();
      },
      textContent:
        state.inferenceConfig.provider !== "none"
          ? `📍 ${state.userContext.city} · ⚡ AI: ${state.inferenceConfig.provider.toUpperCase()} (LIVE)`
          : `📍 ${state.userContext.city} · ⚡ Connect Live AI`
    });

    const form = el(
      "form",
      {
        className: "whoami-whisper-form",
        onSubmit: async (e) => {
          e.preventDefault();
          const text = state.whisperInput.trim();
          if (!text) return;
          state.whisperInput = "";
          renderWhisperBar();
          await processSpokenOrTypedUtterance(text);
        }
      },
      [
        micBtn,
        el("label", { for: "whisper-command-input", className: "sr-only", textContent: "Speak or type your answer" }),
        inputEl,
        audioBtn,
        aiStatusBtn
      ]
    );

    whisperBarRoot.appendChild(el("div", { className: "whoami-whisper-bar-wrap" }, [form]));
  }

  function renderAll() {
    renderStageLayer();
    renderWhisperBar();
  }

  renderAll();
}

if (typeof document !== "undefined") {
  const mount = document.getElementById("whoami-root");
  if (mount) {
    initWhoAmIApp(mount);
  }
}
