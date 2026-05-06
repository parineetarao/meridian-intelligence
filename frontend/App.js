"use strict";

Object.defineProperty(exports, "__esModule", {
  value: true
});
exports["default"] = void 0;
var _react = require("react");
var _useWebSocket2 = require("./hooks/useWebSocket");
var _AgentTracePanel = _interopRequireDefault(require("./components/AgentTracePanel"));
var _RiskBriefViewer = _interopRequireDefault(require("./components/RiskBriefViewer"));
var _Globe = _interopRequireDefault(require("./components/Globe"));
var _LandingOverlay = _interopRequireDefault(require("./components/LandingOverlay"));
var _SystemStatusBar = _interopRequireDefault(require("./components/SystemStatusBar"));
var _constants = require("./constants");
function _interopRequireDefault(e) { return e && e.__esModule ? e : { "default": e }; }
function _slicedToArray(r, e) { return _arrayWithHoles(r) || _iterableToArrayLimit(r, e) || _unsupportedIterableToArray(r, e) || _nonIterableRest(); }
function _nonIterableRest() { throw new TypeError("Invalid attempt to destructure non-iterable instance.\nIn order to be iterable, non-array objects must have a [Symbol.iterator]() method."); }
function _unsupportedIterableToArray(r, a) { if (r) { if ("string" == typeof r) return _arrayLikeToArray(r, a); var t = {}.toString.call(r).slice(8, -1); return "Object" === t && r.constructor && (t = r.constructor.name), "Map" === t || "Set" === t ? Array.from(r) : "Arguments" === t || /^(?:Ui|I)nt(?:8|16|32)(?:Clamped)?Array$/.test(t) ? _arrayLikeToArray(r, a) : void 0; } }
function _arrayLikeToArray(r, a) { (null == a || a > r.length) && (a = r.length); for (var e = 0, n = Array(a); e < a; e++) n[e] = r[e]; return n; }
function _iterableToArrayLimit(r, l) { var t = null == r ? null : "undefined" != typeof Symbol && r[Symbol.iterator] || r["@@iterator"]; if (null != t) { var e, n, i, u, a = [], f = !0, o = !1; try { if (i = (t = t.call(r)).next, 0 === l) { if (Object(t) !== t) return; f = !1; } else for (; !(f = (e = i.call(t)).done) && (a.push(e.value), a.length !== l); f = !0); } catch (r) { o = !0, n = r; } finally { try { if (!f && null != t["return"] && (u = t["return"](), Object(u) !== u)) return; } finally { if (o) throw n; } } return a; } }
function _arrayWithHoles(r) { if (Array.isArray(r)) return r; }
function App() {
  var _finalBrief$analysis;
  var _useState = (0, _react.useState)([]),
    _useState2 = _slicedToArray(_useState, 2),
    countryBaselines = _useState2[0],
    setCountryBaselines = _useState2[1];
  var _useState3 = (0, _react.useState)(null),
    _useState4 = _slicedToArray(_useState3, 2),
    selectedCountry = _useState4[0],
    setSelectedCountry = _useState4[1];
  var _useState5 = (0, _react.useState)(''),
    _useState6 = _slicedToArray(_useState5, 2),
    countryA = _useState6[0],
    setCountryA = _useState6[1];
  var _useState7 = (0, _react.useState)(''),
    _useState8 = _slicedToArray(_useState7, 2),
    countryB = _useState8[0],
    setCountryB = _useState8[1];
  var _useState9 = (0, _react.useState)(true),
    _useState0 = _slicedToArray(_useState9, 2),
    showOverlay = _useState0[0],
    setShowOverlay = _useState0[1];
  var _useState1 = (0, _react.useState)(false),
    _useState10 = _slicedToArray(_useState1, 2),
    briefAnimating = _useState10[0],
    setBriefAnimating = _useState10[1];
  var prevFinalBrief = (0, _react.useRef)(null);
  var _useWebSocket = (0, _useWebSocket2.useWebSocket)(_constants.WS_URL),
    startAnalysis = _useWebSocket.startAnalysis,
    reset = _useWebSocket.reset,
    connectionStatus = _useWebSocket.connectionStatus,
    agentStatuses = _useWebSocket.agentStatuses,
    finalBrief = _useWebSocket.finalBrief,
    stabilityScore = _useWebSocket.stabilityScore,
    error = _useWebSocket.error;
  (0, _react.useEffect)(function () {
    fetch('/data/country_baselines.json').then(function (res) {
      return res.json();
    }).then(function (data) {
      var majorCountries = new Set(Object.keys({
        "India": {
          lat: 20.59,
          lon: 78.96
        },
        "China": {
          lat: 35.86,
          lon: 104.19
        },
        "United States": {
          lat: 37.09,
          lon: -95.71
        },
        "Russia": {
          lat: 61.52,
          lon: 105.31
        },
        "Pakistan": {
          lat: 30.37,
          lon: 69.34
        },
        "Israel": {
          lat: 31.04,
          lon: 34.85
        },
        "Iran": {
          lat: 32.42,
          lon: 53.68
        },
        "Ukraine": {
          lat: 48.37,
          lon: 31.16
        },
        "United Kingdom": {
          lat: 55.37,
          lon: -3.43
        },
        "France": {
          lat: 46.22,
          lon: 2.21
        },
        "Germany": {
          lat: 51.16,
          lon: 10.45
        },
        "Japan": {
          lat: 36.20,
          lon: 138.25
        },
        "South Korea": {
          lat: 35.90,
          lon: 127.76
        },
        "North Korea": {
          lat: 40.33,
          lon: 127.51
        },
        "Saudi Arabia": {
          lat: 23.88,
          lon: 45.07
        },
        "Turkey": {
          lat: 38.96,
          lon: 35.24
        },
        "Brazil": {
          lat: -14.23,
          lon: -51.92
        },
        "Australia": {
          lat: -25.27,
          lon: 133.77
        },
        "Canada": {
          lat: 56.13,
          lon: -106.34
        },
        "South Africa": {
          lat: -30.55,
          lon: 22.93
        },
        "Nigeria": {
          lat: 9.08,
          lon: 8.67
        },
        "Egypt": {
          lat: 26.82,
          lon: 30.80
        },
        "Indonesia": {
          lat: -0.78,
          lon: 113.92
        },
        "Mexico": {
          lat: 23.63,
          lon: -102.55
        },
        "Argentina": {
          lat: -38.41,
          lon: -63.61
        },
        "Syria": {
          lat: 34.80,
          lon: 38.99
        },
        "Yemen": {
          lat: 15.55,
          lon: 48.51
        },
        "Afghanistan": {
          lat: 33.93,
          lon: 67.70
        },
        "Venezuela": {
          lat: 6.42,
          lon: -66.58
        },
        "Myanmar": {
          lat: 21.91,
          lon: 95.95
        }
      }));
      var filteredData = data.filter(function (c) {
        return majorCountries.has(c.name);
      });
      setCountryBaselines(filteredData);
    });
  }, []);

  // Trigger brief slide-in animation when finalBrief transitions from null to value
  (0, _react.useEffect)(function () {
    if (finalBrief && !prevFinalBrief.current) {
      setBriefAnimating(true);
    }
    prevFinalBrief.current = finalBrief;
  }, [finalBrief]);
  var handleCountryClick = function handleCountryClick(countryName) {
    // Dismiss overlay if still showing
    if (showOverlay) {
      setShowOverlay(false);
    }
    var name = countryName.toUpperCase();
    if (!countryA) {
      setCountryA(name);
    } else if (!countryB && name !== countryA) {
      setCountryB(name);
    } else {
      // If both are filled, alternate: replace A if last was B, or B if last was A
      // For simplicity, always replace A and clear B
      setCountryA(name);
      setCountryB('');
    }
  };
  var handleOverlayDismiss = function handleOverlayDismiss() {
    setShowOverlay(false);
  };
  var activeRelationship = finalBrief === null || finalBrief === void 0 || (_finalBrief$analysis = finalBrief.analysis) === null || _finalBrief$analysis === void 0 ? void 0 : _finalBrief$analysis.relationship_details;
  return /*#__PURE__*/React.createElement("div", {
    className: "w-screen h-screen bg-[#050510] overflow-hidden relative"
  }, /*#__PURE__*/React.createElement(_Globe["default"], {
    countryBaselines: countryBaselines,
    activeRelationship: activeRelationship,
    onCountryClick: handleCountryClick,
    queryResult: finalBrief
  }), /*#__PURE__*/React.createElement("div", {
    className: "absolute top-0 right-0 h-full w-[35%] flex flex-col overflow-hidden",
    style: {
      zIndex: 30
    }
  }, /*#__PURE__*/React.createElement(_AgentTracePanel["default"], {
    agentStatuses: agentStatuses,
    connectionStatus: connectionStatus,
    onCountrySubmit: startAnalysis,
    countryA: countryA,
    countryB: countryB,
    setCountryA: setCountryA,
    setCountryB: setCountryB
  }), finalBrief && /*#__PURE__*/React.createElement("div", {
    className: "flex-1 overflow-y-auto ".concat(briefAnimating ? 'brief-slide-in' : ''),
    onAnimationEnd: function onAnimationEnd() {
      return setBriefAnimating(false);
    }
  }, /*#__PURE__*/React.createElement(_RiskBriefViewer["default"], {
    brief: finalBrief
  })), error && /*#__PURE__*/React.createElement("div", {
    className: "p-4 bg-red-900/20 border-t border-red-500/30 text-red-400 text-sm"
  }, error)), /*#__PURE__*/React.createElement(_SystemStatusBar["default"], {
    countryCount: countryBaselines.length || 30,
    agentCount: 4
  }), showOverlay && /*#__PURE__*/React.createElement(_LandingOverlay["default"], {
    onDismiss: handleOverlayDismiss
  }));
}
var _default = exports["default"] = App;
