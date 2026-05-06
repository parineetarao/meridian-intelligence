
require('@babel/register')({ presets: ['@babel/preset-react'] });
const React = require('react');
const ReactDOMServer = require('react-dom/server');
const RiskBriefViewer = require('./src/components/RiskBriefViewer.jsx').default;
const fs = require('fs');
const payload = JSON.parse(fs.readFileSync('../payload.json', 'utf8'));
try {
  let html = ReactDOMServer.renderToString(React.createElement(RiskBriefViewer, { brief: payload.payload }));
  console.log('Success');
} catch(e) {
  console.log('CRASH:', e);
}
