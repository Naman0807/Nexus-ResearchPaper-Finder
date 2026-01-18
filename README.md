# Research Paper Finder

A web application that helps researchers find relevant academic papers from arXiv with AI-powered analysis capabilities.

## Features

- 🔍 **Search Papers**: Search arXiv for recent research papers (last 3-5 months)
- 📝 **AI Summary**: Generate concise summaries of research papers using OpenRouter API
- 💡 **Key Insights**: Extract main findings and contributions from papers
- 🔗 **Related Papers**: Find related research papers based on current paper content
- 🎨 **Modern UI**: Clean, responsive interface with gradient design

## Installation

1. **Clone the repository** (if you have one) or navigate to the project directory
2. **Install dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

3. **Set up your OpenRouter API key**:

   **Option A: Environment Variable (Recommended)**

   ```bash
   export OPENROUTER_API_KEY="your-openrouter-api-key-here"
   ```

   **Option B: Create a .env file**:

   ```bash
   echo "OPENROUTER_API_KEY=your-openrouter-api-key-here" > .env
   ```

4. **Update the API key in the app**:

   Edit `app.py` and replace `'your-openrouter-api-key-here'` with your actual OpenRouter API key, or use the environment variable method above.

## Usage

1. **Run the Flask application**:

   ```bash
   python app.py
   ```

2. **Open your browser** and navigate to:

   ```
   http://localhost:5000
   ```

3. **Use the application**:
   - Enter your research keywords or topic in the search box
   - Select the number of papers you want (5, 10, or 15)
   - Choose sorting preference (Most Recent or Relevance)
   - Click "Search Papers" to find relevant research
   - Use the action buttons for each paper:
     - **📝 Summary**: Get AI-generated summary
     - **💡 Key Insights**: Extract main findings
     - **🔗 Related Papers**: Find similar recent papers

## API Integration

### OpenRouter API

The application uses OpenRouter API for AI-powered analysis. Make sure you have:

- A valid OpenRouter API key
- Sufficient credits for the model usage
- The API key is properly configured in your environment

### arXiv API

The application searches arXiv's public API for recent papers. No API key is required for arXiv access.

## Project Structure

```
nexus-research-finder/
├── app.py                 # Main Flask application
├── requirements.txt        # Python dependencies
├── templates/
│   └── index.html        # HTML template
├── static/               # Static files (CSS, JS, images)
└── README.md            # This file
```

## Configuration

The application can be configured by modifying the following in `app.py`:

- `OPENROUTER_API_KEY`: Your OpenRouter API key
- `OPENROUTER_URL`: OpenRouter API endpoint
- Model selection: Currently using `google/gemma-3-12b-it:free` for cost efficiency
- Date filtering: Currently set to show papers from last 150 days (5 months)

## Error Handling

The application includes error handling for:

- Network issues with arXiv API
- OpenRouter API failures
- Invalid search queries
- Missing API keys

## Browser Compatibility

The application works with modern browsers:

- Chrome 60+
- Firefox 55+
- Safari 12+
- Edge 79+

## Support

If you encounter any issues:

1. Check your OpenRouter API key is correctly set
2. Ensure all dependencies are installed
3. Check your internet connection
4. Verify your API credits are sufficient

## License

This project is open source. Feel free to modify and distribute according to your needs.

---

**Note**: This application uses public arXiv API and requires an OpenRouter API key for AI analysis features.
