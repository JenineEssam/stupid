# FemPharma AI - Drug Metabolism Analysis Platform

A sophisticated web application that visualizes gender-based drug metabolism differences using AI-powered analysis. This project demonstrates how biological sex affects drug processing and provides personalized dosing recommendations.

## 🌟 Features

- **Interactive Drug Metabolism Visualization** - Real-time animation showing how drugs are processed differently in male vs female physiology
- **AI-Powered Risk Analysis** - Machine learning models that predict adverse drug reactions based on gender, age, and dosage
- **Professional Dashboard** - Interactive charts and controls for personalized drug safety analysis
- **Elegant Design** - Clean, professional interface following modern UX principles [[memory:5798492]]
- **Mobile Responsive** - Works seamlessly across all devices

## 🎯 Live Demo

Visit the live application: [FemPharma AI](https://yourusername.github.io/fempharma-ai)

## 📱 Screenshots

The application features:
- Loading screen with animated pill logo
- Statistical overview of gender-based drug risks
- Interactive metabolism comparison visualization
- Real-time dashboard with risk analysis charts
- Results page with personalized recommendations

## 🚀 Getting Started

### Prerequisites

- Web browser (Chrome, Firefox, Safari, Edge)
- No installation required - runs entirely in the browser

### Running Locally

1. Clone the repository:
```bash
git clone https://github.com/yourusername/fempharma-ai.git
cd fempharma-ai
```

2. Open `index.html` in your web browser, or serve it using any local server:
```bash
# Using Python 3
python -m http.server 8000

# Using Node.js (if you have http-server installed)
npx http-server
```

3. Navigate to `http://localhost:8000` in your browser

## 🏗️ Project Structure

```
fempharma-ai/
├── index.html              # Main landing page with loading animation
├── landing.html            # Statistics and features overview  
├── metabolism.html         # Interactive metabolism visualization
├── dashboard.html          # Risk analysis dashboard
├── results.html            # Analysis results page
├── css/
│   └── styles.css          # Main stylesheet for landing pages
├── js/
│   └── animations.js       # Animation scripts and interactions
├── App.css                 # Styles for React-based metabolism page
├── dashboard-styles.css    # Dashboard-specific styles
├── dashboard-script.js     # Dashboard functionality and charts
└── README.md              # Project documentation
```

## 🛠️ Technology Stack

- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **Visualization**: Chart.js for interactive charts
- **Animation**: CSS animations and JavaScript
- **UI Framework**: React (for metabolism visualization)
- **Styling**: Custom CSS with CSS Grid and Flexbox
- **Typography**: Inter font family
- **Hosting**: GitHub Pages

## 📊 Data & Modeling

The application uses a demo pharmacokinetic model that simulates:
- Gender-based metabolism differences
- Age-related pharmacokinetic changes  
- Dose-response relationships
- Time-dependent drug concentrations

**Note**: This is a demonstration application. Real clinical applications would require:
- Integration with actual pharmacokinetic databases
- FDA-approved drug interaction data
- Clinical validation studies
- Medical professional oversight

## 🎨 Design Philosophy

The interface emphasizes:
- **Professional elegance** - Clean, medical-grade appearance
- **Accessibility** - WCAG compliant color schemes and interactions
- **User experience** - Intuitive navigation and clear information hierarchy
- **Visual storytelling** - Animations that enhance understanding of complex concepts

## 🔧 Customization

### Modifying the Demo Model

To integrate real pharmacokinetic data, replace the `computeRiskCurve()` function in `dashboard-script.js` with API calls to your backend:

```javascript
async function computeRiskCurve(params) {
  const response = await fetch('/api/drug-analysis', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(params)
  });
  return response.json();
}
```

### Adding New Medications

Extend the medication dropdown in `dashboard.html` and update the corresponding logic in `dashboard-script.js`.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⚠️ Disclaimer

This application is for demonstration and educational purposes only. It should not be used for actual medical decisions or drug dosing recommendations. Always consult with qualified healthcare professionals for medical advice.

## 📧 Contact

- **Project**: FemPharma AI
- **Purpose**: Gender-based drug metabolism analysis
- **Technology**: Web-based interactive visualization

---

Built with ❤️ for advancing personalized medicine and gender-based healthcare research.
