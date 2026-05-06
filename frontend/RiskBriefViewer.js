"use strict";

function _typeof(o) { "@babel/helpers - typeof"; return _typeof = "function" == typeof Symbol && "symbol" == typeof Symbol.iterator ? function (o) { return typeof o; } : function (o) { return o && "function" == typeof Symbol && o.constructor === Symbol && o !== Symbol.prototype ? "symbol" : typeof o; }, _typeof(o); }
Object.defineProperty(exports, "__esModule", {
  value: true
});
exports["default"] = void 0;
var _react = _interopRequireWildcard(require("react"));
function _interopRequireWildcard(e, t) { if ("function" == typeof WeakMap) var r = new WeakMap(), n = new WeakMap(); return (_interopRequireWildcard = function _interopRequireWildcard(e, t) { if (!t && e && e.__esModule) return e; var o, i, f = { __proto__: null, "default": e }; if (null === e || "object" != _typeof(e) && "function" != typeof e) return f; if (o = t ? n : r) { if (o.has(e)) return o.get(e); o.set(e, f); } for (var _t in e) "default" !== _t && {}.hasOwnProperty.call(e, _t) && ((i = (o = Object.defineProperty) && Object.getOwnPropertyDescriptor(e, _t)) && (i.get || i.set) ? o(f, _t, i) : f[_t] = e[_t]); return f; })(e, t); }
function _slicedToArray(r, e) { return _arrayWithHoles(r) || _iterableToArrayLimit(r, e) || _unsupportedIterableToArray(r, e) || _nonIterableRest(); }
function _nonIterableRest() { throw new TypeError("Invalid attempt to destructure non-iterable instance.\nIn order to be iterable, non-array objects must have a [Symbol.iterator]() method."); }
function _unsupportedIterableToArray(r, a) { if (r) { if ("string" == typeof r) return _arrayLikeToArray(r, a); var t = {}.toString.call(r).slice(8, -1); return "Object" === t && r.constructor && (t = r.constructor.name), "Map" === t || "Set" === t ? Array.from(r) : "Arguments" === t || /^(?:Ui|I)nt(?:8|16|32)(?:Clamped)?Array$/.test(t) ? _arrayLikeToArray(r, a) : void 0; } }
function _arrayLikeToArray(r, a) { (null == a || a > r.length) && (a = r.length); for (var e = 0, n = Array(a); e < a; e++) n[e] = r[e]; return n; }
function _iterableToArrayLimit(r, l) { var t = null == r ? null : "undefined" != typeof Symbol && r[Symbol.iterator] || r["@@iterator"]; if (null != t) { var e, n, i, u, a = [], f = !0, o = !1; try { if (i = (t = t.call(r)).next, 0 === l) { if (Object(t) !== t) return; f = !1; } else for (; !(f = (e = i.call(t)).done) && (a.push(e.value), a.length !== l); f = !0); } catch (r) { o = !0, n = r; } finally { try { if (!f && null != t["return"] && (u = t["return"](), Object(u) !== u)) return; } finally { if (o) throw n; } } return a; } }
function _arrayWithHoles(r) { if (Array.isArray(r)) return r; }
// Utility functions for color and formatting
var getStabilityScoreColor = function getStabilityScoreColor(score) {
  if (score >= 75) return 'text-[#00d4aa]';
  if (score >= 50) return 'text-[#f59e0b]';
  return 'text-[#ef4444]';
};
var getStabilityBarColor = function getStabilityBarColor(score) {
  if (score >= 75) return 'bg-[#00d4aa]/80';
  if (score >= 50) return 'bg-[#f59e0b]/80';
  return 'bg-[#ef4444]/80';
};
var getRelationshipQualityInfo = function getRelationshipQualityInfo(quality) {
  switch (quality === null || quality === void 0 ? void 0 : quality.toUpperCase()) {
    case 'COOPERATIVE':
      return {
        text: 'COOPERATIVE',
        className: 'bg-[#00d4aa]/20 text-[#00d4aa] border-[#00d4aa]/40'
      };
    case 'TENSE':
      return {
        text: 'TENSE',
        className: 'bg-[#f59e0b]/20 text-[#f59e0b] border-[#f59e0b]/40'
      };
    case 'HOSTILE':
      return {
        text: 'HOSTILE',
        className: 'bg-[#ef4444]/20 text-[#ef4444] border-[#ef4444]/40'
      };
    default:
      return {
        text: 'NEUTRAL',
        className: 'bg-gray-500/20 text-gray-300 border-gray-500/40'
      };
  }
};
var getEscalationRiskInfo = function getEscalationRiskInfo(risk) {
  switch (risk === null || risk === void 0 ? void 0 : risk.toUpperCase()) {
    case 'CRITICAL':
      return {
        text: 'CRITICAL',
        className: 'bg-[#ef4444] text-white'
      };
    case 'HIGH':
      return {
        text: 'HIGH',
        className: 'bg-[#ef4444]/20 text-[#ef4444]'
      };
    case 'MEDIUM':
      return {
        text: 'MEDIUM',
        className: 'bg-[#f59e0b]/20 text-[#f59e0b]'
      };
    case 'LOW':
      return {
        text: 'LOW',
        className: 'bg-gray-700 text-gray-300'
      };
    default:
      return {
        text: 'N/A',
        className: 'bg-gray-800 text-gray-400'
      };
  }
};
var getProbabilityColor = function getProbabilityColor(prob) {
  if (prob > 0.6) return 'bg-[#ef4444]';
  if (prob > 0.3) return 'bg-[#f59e0b]';
  return 'bg-[#00d4aa]';
};
var getTrendArrow = function getTrendArrow(trend) {
  if (trend > 0) return /*#__PURE__*/_react["default"].createElement("span", {
    className: "text-[#00d4aa] ml-1"
  }, "\u25B2");
  if (trend < 0) return /*#__PURE__*/_react["default"].createElement("span", {
    className: "text-[#ef4444] ml-1"
  }, "\u25BC");
  return /*#__PURE__*/_react["default"].createElement("span", {
    className: "text-[#94a3b8] ml-1"
  }, "\u2192");
};

// Main component
var RiskBriefViewer = function RiskBriefViewer(_ref) {
  var _agentStatuses$gdelt_, _agentStatuses$un_vot, _agentStatuses$trade_, _agentStatuses$sentim, _ref2, _gdelt$event_intensit, _brief$gdelt_summary, _ref3, _gdelt$trend_directio, _brief$gdelt_summary2, _ref4, _unVoting$alignment_s, _brief$un_voting_summ, _ref5, _unVoting$alignment_t, _brief$un_voting_summ2, _ref6, _trade$trade_volume_u, _brief$trade_summary, _ref7, _trade$leverage_holde, _brief$trade_summary2, _ref8, _sentiment$overall_se, _brief$sentiment_summ, _ref9, _sentiment$sentiment_, _brief$sentiment_summ2;
  var brief = _ref.brief,
    agentStatuses = _ref.agentStatuses;
  if (!brief) return null;

  // Extract agent payloads for data grid
  var gdelt = (agentStatuses === null || agentStatuses === void 0 || (_agentStatuses$gdelt_ = agentStatuses.gdelt_monitor) === null || _agentStatuses$gdelt_ === void 0 ? void 0 : _agentStatuses$gdelt_.payload) || {};
  var unVoting = (agentStatuses === null || agentStatuses === void 0 || (_agentStatuses$un_vot = agentStatuses.un_voting) === null || _agentStatuses$un_vot === void 0 ? void 0 : _agentStatuses$un_vot.payload) || {};
  var trade = (agentStatuses === null || agentStatuses === void 0 || (_agentStatuses$trade_ = agentStatuses.trade_analyser) === null || _agentStatuses$trade_ === void 0 ? void 0 : _agentStatuses$trade_.payload) || {};
  var sentiment = (agentStatuses === null || agentStatuses === void 0 || (_agentStatuses$sentim = agentStatuses.sentiment_analyser) === null || _agentStatuses$sentim === void 0 ? void 0 : _agentStatuses$sentim.payload) || {};

  // Fallback to brief if agent payloads missing
  var event_intensity_score = (_ref2 = (_gdelt$event_intensit = gdelt.event_intensity_score) !== null && _gdelt$event_intensit !== void 0 ? _gdelt$event_intensit : (_brief$gdelt_summary = brief.gdelt_summary) === null || _brief$gdelt_summary === void 0 ? void 0 : _brief$gdelt_summary.event_intensity_score) !== null && _ref2 !== void 0 ? _ref2 : 0;
  var trend_direction = (_ref3 = (_gdelt$trend_directio = gdelt.trend_direction) !== null && _gdelt$trend_directio !== void 0 ? _gdelt$trend_directio : (_brief$gdelt_summary2 = brief.gdelt_summary) === null || _brief$gdelt_summary2 === void 0 ? void 0 : _brief$gdelt_summary2.trend_direction) !== null && _ref3 !== void 0 ? _ref3 : 'stable';
  var alignment_score = (_ref4 = (_unVoting$alignment_s = unVoting.alignment_score) !== null && _unVoting$alignment_s !== void 0 ? _unVoting$alignment_s : (_brief$un_voting_summ = brief.un_voting_summary) === null || _brief$un_voting_summ === void 0 ? void 0 : _brief$un_voting_summ.alignment_score) !== null && _ref4 !== void 0 ? _ref4 : 0;
  var alignment_trend = (_ref5 = (_unVoting$alignment_t = unVoting.alignment_trend) !== null && _unVoting$alignment_t !== void 0 ? _unVoting$alignment_t : (_brief$un_voting_summ2 = brief.un_voting_summary) === null || _brief$un_voting_summ2 === void 0 ? void 0 : _brief$un_voting_summ2.alignment_trend) !== null && _ref5 !== void 0 ? _ref5 : 0;
  var trade_volume_usd = (_ref6 = (_trade$trade_volume_u = trade.trade_volume_usd) !== null && _trade$trade_volume_u !== void 0 ? _trade$trade_volume_u : (_brief$trade_summary = brief.trade_summary) === null || _brief$trade_summary === void 0 ? void 0 : _brief$trade_summary.trade_volume_usd) !== null && _ref6 !== void 0 ? _ref6 : 0;
  var leverage_holder = (_ref7 = (_trade$leverage_holde = trade.leverage_holder) !== null && _trade$leverage_holde !== void 0 ? _trade$leverage_holde : (_brief$trade_summary2 = brief.trade_summary) === null || _brief$trade_summary2 === void 0 ? void 0 : _brief$trade_summary2.leverage_holder) !== null && _ref7 !== void 0 ? _ref7 : '';
  var overall_sentiment = (_ref8 = (_sentiment$overall_se = sentiment.overall_sentiment) !== null && _sentiment$overall_se !== void 0 ? _sentiment$overall_se : (_brief$sentiment_summ = brief.sentiment_summary) === null || _brief$sentiment_summ === void 0 ? void 0 : _brief$sentiment_summ.overall_sentiment) !== null && _ref8 !== void 0 ? _ref8 : 0;
  var sentiment_by_domain = (_ref9 = (_sentiment$sentiment_ = sentiment.sentiment_by_domain) !== null && _sentiment$sentiment_ !== void 0 ? _sentiment$sentiment_ : (_brief$sentiment_summ2 = brief.sentiment_summary) === null || _brief$sentiment_summ2 === void 0 ? void 0 : _brief$sentiment_summ2.sentiment_by_domain) !== null && _ref9 !== void 0 ? _ref9 : {};

  // Find dominant sentiment domain
  var dominantDomain = '';
  var maxSent = 0;
  for (var _i = 0, _Object$entries = Object.entries(sentiment_by_domain || {}); _i < _Object$entries.length; _i++) {
    var _Object$entries$_i = _slicedToArray(_Object$entries[_i], 2),
      domain = _Object$entries$_i[0],
      value = _Object$entries$_i[1];
    if (Math.abs(value) > Math.abs(maxSent)) {
      maxSent = value;
      dominantDomain = domain;
    }
  }

  // Formatters
  var formatUSD = function formatUSD(n) {
    if (!n) return '$0bn';
    return "$".concat((n / 1e9).toFixed(1), "bn");
  };
  var formatSentiment = function formatSentiment(n) {
    return n >= 0 ? "+".concat(n.toFixed(2)) : n.toFixed(2);
  };

  // Extract main brief fields
  var country_a = brief.country_a,
    country_b = brief.country_b,
    stability_score = brief.stability_score,
    relationship_quality = brief.relationship_quality,
    executive_summary = brief.executive_summary,
    _brief$top_flashpoint = brief.top_flashpoints,
    top_flashpoints = _brief$top_flashpoint === void 0 ? [] : _brief$top_flashpoint,
    _brief$escalation_sig = brief.escalation_signals,
    escalation_signals = _brief$escalation_sig === void 0 ? [] : _brief$escalation_sig,
    _brief$de_escalation_ = brief.de_escalation_signals,
    de_escalation_signals = _brief$de_escalation_ === void 0 ? [] : _brief$de_escalation_,
    escalation_probability_90d = brief.escalation_probability_90d,
    _brief$data_availabil = brief.data_availability,
    data_availability = _brief$data_availabil === void 0 ? {} : _brief$data_availabil,
    _brief$data_freshness = brief.data_freshness,
    data_freshness = _brief$data_freshness === void 0 ? {} : _brief$data_freshness,
    generated_at = brief.generated_at;

  // State for flashpoint expand
  var _useState = (0, _react.useState)(null),
    _useState2 = _slicedToArray(_useState, 2),
    expandedFlashpoint = _useState2[0],
    setExpandedFlashpoint = _useState2[1];

  // Stability gauge tick/label positions
  var gaugeTicks = [0, 25, 50, 75, 100];
  var gaugeLabels = [{
    pos: 0,
    label: 'CONFLICT'
  }, {
    pos: 25,
    label: 'CRITICAL'
  }, {
    pos: 50,
    label: 'TENSE'
  }, {
    pos: 75,
    label: 'STABLE'
  }, {
    pos: 100,
    label: 'COOPERATIVE'
  }];

  // Relationship badge
  var qualityInfo = getRelationshipQualityInfo(relationship_quality);

  // Escalation probability
  var escProb = Math.round((escalation_probability_90d || 0) * 100);

  // Timestamp
  var genTime = generated_at ? new Date(generated_at).toLocaleString() : 'N/A';
  return /*#__PURE__*/_react["default"].createElement("div", {
    className: "w-full h-full flex flex-col font-['Space_Grotesk'] text-[#e2e8f0] bg-transparent"
  }, /*#__PURE__*/_react["default"].createElement("div", {
    className: "w-full flex items-center justify-between px-0 py-0 bg-black/40 border-b border-[#00d4aa]/20",
    style: {
      minHeight: 64
    }
  }, /*#__PURE__*/_react["default"].createElement("div", {
    className: "flex flex-col gap-1 pl-5 py-2"
  }, /*#__PURE__*/_react["default"].createElement("span", {
    className: "tracking-widest uppercase text-[10px] text-[#00d4aa]/40 font-bold"
  }, "UNCLASSIFIED // FOR DEMONSTRATION"), /*#__PURE__*/_react["default"].createElement("span", {
    className: "tracking-wider uppercase text-2xl font-bold text-[#e2e8f0]"
  }, country_a, " \u2014 ", country_b)), /*#__PURE__*/_react["default"].createElement("div", {
    className: "flex flex-col items-end pr-6 py-2"
  }, /*#__PURE__*/_react["default"].createElement("span", {
    className: "font-mono text-[48px] leading-none font-bold ".concat(getStabilityScoreColor(stability_score))
  }, Math.round(stability_score)), /*#__PURE__*/_react["default"].createElement("span", {
    className: "mt-1 px-2 py-0.5 border text-xs font-bold tracking-widest uppercase ".concat(qualityInfo.className, " border-solid"),
    style: {
      borderWidth: 1
    }
  }, qualityInfo.text), /*#__PURE__*/_react["default"].createElement("span", {
    className: "text-[10px] text-[#94a3b8] font-mono mt-1"
  }, "GENERATED ", genTime))), /*#__PURE__*/_react["default"].createElement("div", {
    className: "w-full grid grid-cols-2 grid-rows-2 gap-4 px-6 py-6 bg-transparent"
  }, /*#__PURE__*/_react["default"].createElement("div", {
    className: "bg-black/30 border-t-2 p-4 flex flex-col",
    style: {
      borderTopColor: event_intensity_score > 60 ? '#ef4444' : event_intensity_score > 30 ? '#f59e0b' : '#00d4aa'
    }
  }, /*#__PURE__*/_react["default"].createElement("span", {
    className: "tracking-widest uppercase text-xs text-[#94a3b8] mb-1"
  }, "CONFLICT INTENSITY"), /*#__PURE__*/_react["default"].createElement("span", {
    className: "font-mono text-[36px] ".concat(event_intensity_score > 60 ? 'text-[#ef4444]' : event_intensity_score > 30 ? 'text-[#f59e0b]' : 'text-[#00d4aa]')
  }, Math.round(event_intensity_score), "/100 ", getTrendArrow(trend_direction === 'escalating' ? 1 : trend_direction === 'de_escalating' ? -1 : 0)), /*#__PURE__*/_react["default"].createElement("span", {
    className: "text-xs text-[#94a3b8] mt-1"
  }, trend_direction === null || trend_direction === void 0 ? void 0 : trend_direction.replace('_', ' ').toUpperCase())), /*#__PURE__*/_react["default"].createElement("div", {
    className: "bg-black/30 border-t-2 p-4 flex flex-col",
    style: {
      borderTopColor: alignment_score > 70 ? '#00d4aa' : alignment_score > 40 ? '#f59e0b' : '#ef4444'
    }
  }, /*#__PURE__*/_react["default"].createElement("span", {
    className: "tracking-widest uppercase text-xs text-[#94a3b8] mb-1"
  }, "DIPLOMATIC ALIGNMENT"), /*#__PURE__*/_react["default"].createElement("span", {
    className: "font-mono text-[36px] ".concat(alignment_score > 70 ? 'text-[#00d4aa]' : alignment_score > 40 ? 'text-[#f59e0b]' : 'text-[#ef4444]')
  }, Math.round(alignment_score), "%"), /*#__PURE__*/_react["default"].createElement("span", {
    className: "text-xs text-[#94a3b8] mt-1"
  }, alignment_trend > 0 ? '+' : '', alignment_trend.toFixed(2), " trend")), /*#__PURE__*/_react["default"].createElement("div", {
    className: "bg-black/30 border-t-2 p-4 flex flex-col",
    style: {
      borderTopColor: trade_volume_usd > 100e9 ? '#00d4aa' : trade_volume_usd > 10e9 ? '#f59e0b' : '#ef4444'
    }
  }, /*#__PURE__*/_react["default"].createElement("span", {
    className: "tracking-widest uppercase text-xs text-[#94a3b8] mb-1"
  }, "TRADE VOLUME"), /*#__PURE__*/_react["default"].createElement("span", {
    className: "font-mono text-[36px] ".concat(trade_volume_usd > 100e9 ? 'text-[#00d4aa]' : trade_volume_usd > 10e9 ? 'text-[#f59e0b]' : 'text-[#ef4444]')
  }, formatUSD(trade_volume_usd)), /*#__PURE__*/_react["default"].createElement("span", {
    className: "text-xs text-[#94a3b8] mt-1"
  }, leverage_holder ? "Leverage: ".concat(leverage_holder) : '')), /*#__PURE__*/_react["default"].createElement("div", {
    className: "bg-black/30 border-t-2 p-4 flex flex-col",
    style: {
      borderTopColor: overall_sentiment > 0.2 ? '#00d4aa' : overall_sentiment < -0.2 ? '#ef4444' : '#f59e0b'
    }
  }, /*#__PURE__*/_react["default"].createElement("span", {
    className: "tracking-widest uppercase text-xs text-[#94a3b8] mb-1"
  }, "SENTIMENT INDEX"), /*#__PURE__*/_react["default"].createElement("span", {
    className: "font-mono text-[36px] ".concat(overall_sentiment > 0.2 ? 'text-[#00d4aa]' : overall_sentiment < -0.2 ? 'text-[#ef4444]' : 'text-[#f59e0b]')
  }, formatSentiment(overall_sentiment)), /*#__PURE__*/_react["default"].createElement("span", {
    className: "text-xs text-[#94a3b8] mt-1"
  }, dominantDomain ? "Dominant: ".concat(dominantDomain) : ''))), /*#__PURE__*/_react["default"].createElement("div", {
    className: "w-full px-6 py-4 border-l-4 border-[#00d4aa] bg-[rgba(0,212,170,0.03)]",
    style: {
      borderLeftWidth: 2
    }
  }, /*#__PURE__*/_react["default"].createElement("div", {
    className: "tracking-widest uppercase text-xs text-[#00d4aa] mb-1"
  }, "EXECUTIVE SUMMARY"), /*#__PURE__*/_react["default"].createElement("div", {
    className: "text-[#94a3b8] text-base leading-relaxed"
  }, executive_summary)), /*#__PURE__*/_react["default"].createElement("div", {
    className: "w-full px-6 pt-6"
  }, /*#__PURE__*/_react["default"].createElement("div", {
    className: "flex items-center justify-between mb-2"
  }, /*#__PURE__*/_react["default"].createElement("span", {
    className: "tracking-widest uppercase text-xs text-[#94a3b8]"
  }, "THREAT ASSESSMENT"), /*#__PURE__*/_react["default"].createElement("span", {
    className: "ml-2 px-2 py-0.5 rounded-none font-mono text-xs font-bold bg-[#ef4444]/20 text-[#ef4444] border border-[#ef4444]/30"
  }, escProb, "%")), /*#__PURE__*/_react["default"].createElement("div", {
    className: "divide-y divide-[#222b3a]/60"
  }, top_flashpoints.map(function (fp, idx) {
    var riskInfo = getEscalationRiskInfo(fp.escalation_risk);
    var expanded = expandedFlashpoint === idx;
    return /*#__PURE__*/_react["default"].createElement("div", {
      key: idx,
      className: "flex items-start py-3"
    }, /*#__PURE__*/_react["default"].createElement("span", {
      className: "min-w-[70px] px-2 py-1 mr-3 text-xs font-bold tracking-widest uppercase text-center ".concat(riskInfo.className, " rounded-none"),
      style: {
        borderRadius: 0
      }
    }, riskInfo.text), /*#__PURE__*/_react["default"].createElement("div", {
      className: "flex-1"
    }, /*#__PURE__*/_react["default"].createElement("div", {
      className: "font-bold text-[#e2e8f0] text-sm mb-1"
    }, fp.title), /*#__PURE__*/_react["default"].createElement("div", {
      className: "text-[#94a3b8] text-xs leading-snug line-clamp-2",
      style: {
        WebkitLineClamp: expanded ? 'unset' : 2,
        display: '-webkit-box',
        WebkitBoxOrient: 'vertical',
        overflow: 'hidden'
      }
    }, fp.description), fp.description && fp.description.length > 120 && /*#__PURE__*/_react["default"].createElement("button", {
      className: "mt-1 text-[#00d4aa] text-xs font-mono underline",
      onClick: function onClick() {
        return setExpandedFlashpoint(expanded ? null : idx);
      }
    }, expanded ? 'Collapse' : 'Expand')));
  }))), /*#__PURE__*/_react["default"].createElement("div", {
    className: "w-full px-6 py-6 grid grid-cols-2 gap-6"
  }, /*#__PURE__*/_react["default"].createElement("div", {
    className: "border-l-4 border-[#ef4444] pl-4"
  }, /*#__PURE__*/_react["default"].createElement("div", {
    className: "tracking-widest uppercase text-xs text-[#ef4444] mb-2"
  }, "ESCALATION TRIGGERS"), escalation_signals.length === 0 && /*#__PURE__*/_react["default"].createElement("div", {
    className: "text-[#94a3b8] text-xs"
  }, "None detected."), escalation_signals.map(function (signal, i) {
    return /*#__PURE__*/_react["default"].createElement("div", {
      key: i,
      className: "flex items-start mb-1"
    }, /*#__PURE__*/_react["default"].createElement("span", {
      className: "font-mono text-[#ef4444] text-sm mr-2"
    }, i + 1, "."), /*#__PURE__*/_react["default"].createElement("span", {
      className: "text-[#e2e8f0] text-xs"
    }, signal));
  })), /*#__PURE__*/_react["default"].createElement("div", {
    className: "border-l-4 border-[#00d4aa] pl-4"
  }, /*#__PURE__*/_react["default"].createElement("div", {
    className: "tracking-widest uppercase text-xs text-[#00d4aa] mb-2"
  }, "STABILISATION SIGNALS"), de_escalation_signals.length === 0 && /*#__PURE__*/_react["default"].createElement("div", {
    className: "text-[#94a3b8] text-xs"
  }, "None detected."), de_escalation_signals.map(function (signal, i) {
    return /*#__PURE__*/_react["default"].createElement("div", {
      key: i,
      className: "flex items-start mb-1"
    }, /*#__PURE__*/_react["default"].createElement("span", {
      className: "font-mono text-[#00d4aa] text-sm mr-2"
    }, i + 1, "."), /*#__PURE__*/_react["default"].createElement("span", {
      className: "text-[#e2e8f0] text-xs"
    }, signal));
  }))), /*#__PURE__*/_react["default"].createElement("div", {
    className: "w-full flex items-center justify-between px-6 py-3 bg-black/40 border-t border-[#00d4aa]/20 mt-auto"
  }, /*#__PURE__*/_react["default"].createElement("div", {
    className: "flex items-center gap-4"
  }, Object.entries(data_availability).map(function (_ref0) {
    var _ref1 = _slicedToArray(_ref0, 2),
      agent = _ref1[0],
      available = _ref1[1];
    return /*#__PURE__*/_react["default"].createElement("div", {
      key: agent,
      className: "flex items-center gap-1"
    }, /*#__PURE__*/_react["default"].createElement("span", {
      className: "w-2 h-2 rounded-full ".concat(available ? 'bg-[#00d4aa]' : 'bg-[#ef4444]')
    }), /*#__PURE__*/_react["default"].createElement("span", {
      className: "text-xs font-mono ".concat(available ? 'text-[#00d4aa]' : 'text-[#ef4444] line-through')
    }, agent.toUpperCase()), /*#__PURE__*/_react["default"].createElement("span", {
      className: "text-[10px] text-[#94a3b8] font-mono"
    }, data_freshness !== null && data_freshness !== void 0 && data_freshness[agent] ? data_freshness[agent] : ''));
  })), /*#__PURE__*/_react["default"].createElement("div", {
    className: "text-xs font-mono text-[#94a3b8] tracking-widest"
  }, "POWERED BY GDELT \xB7 UN COMTRADE \xB7 XLM-RoBERTa \xB7 LLAMA 3.3"), /*#__PURE__*/_react["default"].createElement("div", {
    className: "flex items-center gap-2"
  }, /*#__PURE__*/_react["default"].createElement("span", {
    className: "text-xs font-mono text-[#94a3b8]"
  }, "ESC. PROB:"), /*#__PURE__*/_react["default"].createElement("span", {
    className: "font-mono text-2xl text-[#ef4444]"
  }, escProb, "%"))));
};
var _default = exports["default"] = RiskBriefViewer;
