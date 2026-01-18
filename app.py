from flask import Flask, render_template, request, jsonify
import requests
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
import os
import re
from urllib.parse import quote
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

def format_date(date_str):
    """Convert various date formats to DD-MM-YYYY"""
    try:
        # Handle different date formats from arXiv
        if 'T' in date_str:
            # ISO format with time
            date_obj = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        else:
            # Try parsing as common date formats
            date_obj = datetime.strptime(date_str, '%Y-%m-%d')
        return date_obj.strftime('%d-%m-%Y')
    except:
        try:
            # Try parsing as datetime with time
            date_obj = datetime.strptime(date_str[:19], '%Y-%m-%d %H:%M:%S')
            return date_obj.strftime('%d-%m-%Y')
        except:
            # Return original if can't parse
            return date_str

# OpenRouter API configuration
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

def search_arxiv(query, max_results=10, sort_by="submittedDate"):
    """
    Search arXiv for papers based on query
    sort_by: "submittedDate" for recent, "relevance" for relevance
    """
    try:
        # Build better search query - search in title and abstract for better relevance
        # Use AND operator for multiple terms to improve relevance
        search_terms = query.strip().split()
        if len(search_terms) > 1:
            # For multi-word queries, search in title first (more relevant)
            formatted_query = f"ti:{quote(search_terms[0])}"
            for term in search_terms[1:]:
                formatted_query += f"+AND+ti:{quote(term)}"
            # Also include abstract search as backup
            abstract_query = f"all:{quote(query.replace(' ', '+'))}"
            search_query = f"({formatted_query})+OR+({abstract_query})"
        else:
            # For single term, search in title and abstract
            search_query = f"ti:{quote(query)}+OR+all:{quote(query)}"
        
# Build URL with better search parameters - simpler approach without complex date filtering
        base_url = "http://export.arxiv.org/api/query?"
        if sort_by == "submittedDate":
            url = f"{base_url}search_query={search_query}&start=0&max_results={max_results}&sortBy=submittedDate&sortOrder=descending"
        else:
            url = f"{base_url}search_query={search_query}&start=0&max_results={max_results}&sortBy=relevance&sortOrder=descending"
        
        # Parse the feed
        with urllib.request.urlopen(url) as response:
            xml_data = response.read().decode('utf-8')
        
        root = ET.fromstring(xml_data)
        papers = []
        query_terms = [term.lower() for term in query.split()]
        
        # Define XML namespace
        ns = {'atom': 'http://www.w3.org/2005/Atom'}
        
        for entry in root.findall('atom:entry', ns):
            # Extract title
            title_elem = entry.find('atom:title', ns)
            title = title_elem.text.lower() if title_elem is not None and title_elem.text is not None else ""
            
            # Extract abstract
            summary_elem = entry.find('atom:summary', ns)
            abstract_text = summary_elem.text.lower() if summary_elem is not None and summary_elem.text is not None else ""
            summary = abstract_text[:500]  # Use first 500 chars for relevance checking
            
            # Calculate relevance score
            relevance_score = 0
            for term in query_terms:
                if term in title:
                    relevance_score += 3  # Title matches are most important
                if term in summary:
                    relevance_score += 1  # Abstract matches are less important
            
            # Only include papers with some relevance
            if relevance_score == 0:
                continue
            
            # Get publication date and filter for last 3-5 months
            published_elem = entry.find('atom:published', ns)
            if published_elem is not None and published_elem.text is not None:
                published_date_str = published_elem.text
                try:
                    paper_date = datetime.fromisoformat(published_date_str.replace('Z', '+00:00'))
                    cutoff_date = datetime.now() - timedelta(days=150)  # 5 months
                    if paper_date < cutoff_date:
                        continue
                except:
                    pass
            
            # Extract authors
            authors = []
            for author in entry.findall('atom:author/atom:name', ns):
                if author.text is not None:
                    authors.append(author.text)
            
            # Extract abstract for display
            abstract = summary_elem.text if summary_elem is not None and summary_elem.text is not None else "No abstract available"
            
            # Extract arXiv ID
            id_elem = entry.find('atom:id', ns)
            arxiv_id = id_elem.text.split('/')[-1] if id_elem is not None and id_elem.text is not None else "Unknown"
            
            # Extract link
            link_elem = entry.find('atom:link[@rel="alternate"]', ns)
            link = link_elem.get('href') if link_elem is not None else ""
            
            # Extract categories
            categories = []
            for category in entry.findall('atom:category', ns):
                if category.get('term') is not None:
                    categories.append(category.get('term'))
            
            # Extract published date for display
            published_display = published_elem.text if published_elem is not None and published_elem.text is not None else "Unknown"
            
            papers.append({
                'title': title_elem.text if title_elem is not None and title_elem.text is not None else "Unknown Title",
                'authors': authors,
                'abstract': abstract,
                'arxiv_id': arxiv_id,
                'published': format_date(published_display),
                'link': link,
                'categories': categories,
                'relevance_score': relevance_score
            })
        
        # Sort by relevance (highest first), then by date
        papers.sort(key=lambda x: (-x['relevance_score'], x['published']), reverse=True)
        
        # Remove relevance_score from final output
        for paper in papers:
            paper.pop('relevance_score', None)
        
        return papers[:max_results]
    
    except Exception as e:
        print(f"Error searching arXiv: {e}")
        return []

def analyze_paper_with_openrouter(paper, analysis_type="summary"):
    """
    Use OpenRouter API to analyze paper
    analysis_type: "summary", "insights", "related"
    """
    try:
        if not OPENROUTER_API_KEY or OPENROUTER_API_KEY == 'your-openrouter-api-key-here':
            return {"error": "OpenRouter API key not configured"}
        
        # Prepare the prompt based on analysis type
        if analysis_type == "summary":
            prompt = f"""Please provide a concise summary of this research paper in 3-4 sentences. Focus on the main contribution, methodology, and key findings.

Title: {paper['title']}
Authors: {', '.join(paper['authors'][:3])}
Abstract: {paper['abstract']}

Summary:"""
        
        elif analysis_type == "insights":
            prompt = f"""Extract the key insights and main contributions from this research paper. List 3-5 bullet points highlighting the most important findings or innovations.

Title: {paper['title']}
Authors: {', '.join(paper['authors'][:3])}
Abstract: {paper['abstract']}

Key Insights:"""
        
        elif analysis_type == "related":
            prompt = f"""Based on this paper, suggest 3-5 search queries to find related recent research papers from the last 3-5 months. These should help find similar work, follow-up research, or papers in the same domain.

Title: {paper['title']}
Authors: {', '.join(paper['authors'][:3])}
Abstract: {paper['abstract']}

Related Search Queries:"""
        
        # Make API request
        headers = {
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": "google/gemma-3-12b-it:free",  # Using a cost-effective model
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "max_tokens": 500,
            "temperature": 0.7
        }
        
        response = requests.post(OPENROUTER_URL, headers=headers, json=data, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            content = result['choices'][0]['message']['content'].strip()
            return {"content": content}
        else:
            return {"error": f"API request failed with status {response.status_code}"}
    
    except Exception as e:
        return {"error": f"Error analyzing paper: {str(e)}"}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/search')
def search():
    query = request.args.get('query', '')
    num_papers = int(request.args.get('num_papers', 5))
    sort_by = request.args.get('sort_by', 'submittedDate')
    
    if not query:
        return jsonify({'error': 'No query provided'})
    
    papers = search_arxiv(query, max_results=num_papers, sort_by=sort_by)
    
    return jsonify({
        'papers': papers,
        'query': query,
        'count': len(papers)
    })

@app.route('/analyze')
def analyze():
    paper_data = request.args.get('paper', '')
    analysis_type = request.args.get('type', 'summary')
    
    if not paper_data:
        return jsonify({'error': 'No paper data provided'})
    
    try:
        import json
        paper = json.loads(paper_data)
        result = analyze_paper_with_openrouter(paper, analysis_type)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': f'Error processing request: {str(e)}'})

@app.route('/related')
def related():
    paper_data = request.args.get('paper', '')
    
    if not paper_data:
        return jsonify({'error': 'No paper data provided'})
    
    try:
        import json
        paper = json.loads(paper_data)
        
        # Get related search queries first
        queries_result = analyze_paper_with_openrouter(paper, "related")
        
        if 'error' in queries_result:
            return jsonify({'error': queries_result['error']})
        
        # Extract search queries from the response
        queries_text = queries_result['content']
        queries = []
        
        # Try to extract numbered or bulleted queries
        lines = queries_text.split('\n')
        for line in lines:
            line = line.strip()
            if line and (line[0].isdigit() or line.startswith('-') or line.startswith('•')):
                # Remove numbering/bullets and clean up
                clean_query = re.sub(r'^[\d\.\-\•\s]+', '', line).strip()
                if clean_query:
                    queries.append(clean_query)
        
        # If no structured queries found, use the whole text as one query
        if not queries:
            queries = [queries_text]
        
        # Search for related papers using each query (limit to 2 results each)
        related_papers = []
        for query in queries[:3]:  # Use top 3 queries
            papers = search_arxiv(query, max_results=2, sort_by="submittedDate")
            related_papers.extend(papers)
        
        # Remove duplicates and limit results
        seen_ids = set()
        unique_papers = []
        for paper in related_papers:
            if paper['arxiv_id'] not in seen_ids:
                seen_ids.add(paper['arxiv_id'])
                unique_papers.append(paper)
        
        return jsonify({
            'related_papers': unique_papers[:8],  # Limit to 8 related papers
            'queries_used': queries[:3]
        })
    
    except Exception as e:
        return jsonify({'error': f'Error finding related papers: {str(e)}'})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)