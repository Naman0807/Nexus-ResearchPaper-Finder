# AGENTS.md - Development Guide for Nexus Research Finder

This document provides guidelines for agentic coding agents working on the Nexus Research Finder project.

## Project Overview

A Flask-based web application that searches arXiv for academic papers and provides AI-powered analysis using the OpenRouter API. The application features a modern UI built with Tailwind CSS and includes paper search, AI summarization, key insights extraction, and related paper discovery.

## Development Commands

### Running the Application
```bash
# Start the Flask development server
python app.py

# The application runs on http://localhost:5000
```

### Environment Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Activate virtual environment (if using venv)
source venv/bin/activate  # Unix/Mac
venv\Scripts\activate     # Windows
```

### Testing
Currently no formal test suite exists. Manual testing involves:
1. Start the application with `python app.py`
2. Test search functionality with various queries
3. Verify AI analysis features work with valid OpenRouter API key
4. Test error handling for network failures

## Code Style Guidelines

### Python Structure
- **File organization**: Single-file Flask application (`app.py`) with modular functions
- **Imports**: Standard library imports first, then third-party, then local imports
  ```python
  from flask import Flask, render_template, request, jsonify
  import requests
  import urllib.request
  import xml.etree.ElementTree as ET
  from datetime import datetime, timedelta
  import os
  import re
  from urllib.parse import quote
  from dotenv import load_dotenv
  ```

### Naming Conventions
- **Functions**: `snake_case` with descriptive names
  ```python
  def format_date(date_str):
  def search_arxiv(query, max_results=10, sort_by="submittedDate"):
  def analyze_paper_with_openrouter(paper, analysis_type="summary"):
  ```
- **Variables**: `snake_case` for all variables
- **Constants**: `UPPER_SNAKE_CASE` for configuration constants
  ```python
  OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
  OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
  ```
- **Routes**: `lowercase` with underscores for multi-word routes
  ```python
  @app.route('/search')
  @app.route('/analyze')
  @app.route('/related')
  ```

### Error Handling
- **API calls**: Always wrap in try-catch blocks with meaningful error messages
  ```python
  try:
      # API call logic
      response = requests.post(OPENROUTER_URL, headers=headers, json=data, timeout=30)
      if response.status_code == 200:
          return {"content": content}
      else:
          return {"error": f"API request failed with status {response.status_code}"}
  except Exception as e:
      return {"error": f"Error analyzing paper: {str(e)}"}
  ```

- **Input validation**: Check for required parameters and provide clear error messages
  ```python
  if not query:
      return jsonify({'error': 'No query provided'})
  
  if not OPENROUTER_API_KEY or OPENROUTER_API_KEY == 'your-openrouter-api-key-here':
      return {"error": "OpenRouter API key not configured"}
  ```

### Data Structures
- **Paper objects**: Use dictionaries with consistent keys
  ```python
  paper = {
      'title': str,
      'authors': list,
      'abstract': str,
      'arxiv_id': str,
      'published': str,
      'link': str,
      'categories': list
  }
  ```

- **API responses**: Standardize JSON response format
  ```python
  return jsonify({
      'papers': papers,
      'query': query,
      'count': len(papers)
  })
  ```

### HTML/JavaScript Structure
- **Templating**: Use Jinja2 template engine with semantic HTML5
- **CSS Framework**: Tailwind CSS with custom configuration
- **JavaScript**: Modern ES6+ with async/await for API calls
- **Event handling**: Use event listeners for form submissions and button clicks
  ```javascript
  searchForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      // Handle form submission
  });
  ```

### API Integration
- **arXiv API**: Use their public XML feed API with urllib.request
- **OpenRouter API**: Use requests library with proper authentication headers
- **Rate limiting**: Implement reasonable timeouts (30s) for external API calls
- **Data parsing**: Handle XML parsing robustly with fallbacks for missing elements

### UI/UX Patterns
- **Loading states**: Show spinners and progress indicators during async operations
- **Error display**: Use consistent error styling with red accents and clear messaging
- **Responsive design**: Mobile-first approach using Tailwind's responsive utilities
- **Accessibility**: Include proper ARIA labels and semantic HTML structure

### Configuration Management
- **Environment variables**: Use python-dotenv for API keys and configuration
- **Default values**: Provide sensible defaults for optional parameters
- **Debug mode**: Enable debug mode in development, disable in production

### Performance Considerations
- **Date filtering**: Filter papers by date (last 150 days) to limit results
- **Relevance scoring**: Implement basic relevance scoring for better search results
- **Caching**: No current caching, but consider implementing for frequently accessed papers
- **Timeouts**: Set reasonable timeouts for external API calls

## Common Development Tasks

### Adding New API Endpoints
1. Define route with `@app.route('/endpoint')`
2. Extract request parameters using `request.args.get()`
3. Implement business logic in separate functions
4. Return JSON responses using `jsonify()`
5. Add error handling with try-catch blocks

### Modifying Frontend
1. Update HTML in `templates/index.html`
2. Modify JavaScript within `<script>` tags
3. Use Tailwind classes for styling
4. Ensure responsive design with mobile-first approach
5. Add loading states for async operations

### Updating Paper Analysis
1. Modify prompts in `analyze_paper_with_openrouter()` function
2. Adjust max_tokens and temperature parameters as needed
3. Update frontend to handle new analysis types
4. Test with various paper content types

## Security Considerations
- **API keys**: Store in environment variables, never commit to repository
- **Input sanitization**: Use `escapeHtml()` for user-facing content
- **URL encoding**: Properly encode search parameters for API calls
- **CORS**: Flask handles CORS for same-origin requests

## Deployment Notes
- **Python version**: Compatible with Python 3.8+
- **Dependencies**: Minimal dependencies (Flask, requests, feedparser, python-dotenv)
- **Port**: Default port 5000, configurable in `app.py`
- **Host**: Runs on 0.0.0.0 for containerization compatibility