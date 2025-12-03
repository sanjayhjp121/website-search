'use client';

import { useState } from 'react';
import axios from 'axios';

interface SearchResult {
  text: string;
  score: number;
  url: string;
  token_count: number;
  html?: string;
  title?: string;
}

export default function Home() {
  const [url, setUrl] = useState('');
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<SearchResult[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [expandedHtml, setExpandedHtml] = useState<Set<number>>(new Set());

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setResults([]);
    setExpandedHtml(new Set());
    
    if (!url || !query) {
      setError('Please provide both URL and search query');
      return;
    }

    setLoading(true);
    
    try {
      const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
      const response = await axios.post(`${apiUrl}/api/search`, {
        url,
        query
      });
      
      setResults(response.data.results || []);
    } catch (err) {
      const error = err as { response?: { data?: { detail?: string } } };
      setError(error.response?.data?.detail || 'An error occurred while searching');
    } finally {
      setLoading(false);
    }
  };

  const toggleHtmlView = (index: number) => {
    const newExpanded = new Set(expandedHtml);
    if (newExpanded.has(index)) {
      newExpanded.delete(index);
    } else {
      newExpanded.add(index);
    }
    setExpandedHtml(newExpanded);
  };

  const getPathFromUrl = (urlString: string) => {
    try {
      const urlObj = new URL(urlString);
      return urlObj.pathname || '/';
    } catch {
      return '/';
    }
  };

  return (
    <div className="min-h-screen bg-white py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-6xl mx-auto">
        <div className="text-center mb-10">
          <h1 className="text-4xl font-bold text-gray-900 mb-3">
            Website Content Search
          </h1>
          <p className="text-lg text-gray-600">
            Search through website content with precision.
          </p>
        </div>

        <form onSubmit={handleSubmit} className="mb-10">
          <div className="flex gap-4 items-end">
            <div className="flex-1">
              <label htmlFor="url" className="block text-sm font-medium text-gray-700 mb-2">
                URL
              </label>
              <input
                type="url"
                id="url"
                value={url}
                onChange={(e) => setUrl(e.target.value)}
                placeholder="https://example.com"
                className="w-full px-4 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white text-gray-900"
                required
              />
            </div>
            
            <div className="flex-1">
              <label htmlFor="query" className="block text-sm font-medium text-gray-700 mb-2">
                Search Query
              </label>
              <input
                type="text"
                id="query"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Enter your search query"
                className="w-full px-4 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent bg-white text-gray-900"
                required
              />
            </div>
            
            <button
              type="submit"
              disabled={loading}
              className="bg-blue-600 hover:bg-blue-700 disabled:bg-blue-400 text-white font-medium py-2 px-8 rounded-md transition-colors duration-200 h-[42px]"
            >
              {loading ? 'Searching...' : 'Search'}
            </button>
          </div>
        </form>

        {error && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-6">
            <p className="text-red-800">{error}</p>
          </div>
        )}

        {results.length > 0 && (
          <div>
            <h2 className="text-2xl font-semibold text-gray-900 mb-6">
              Search Results
            </h2>
            <div className="space-y-6">
              {results.map((result, index) => {
                const matchPercentage = Math.round(result.score * 100);
                const isExpanded = expandedHtml.has(index);
                const path = getPathFromUrl(result.url);
                const title = result.title || result.text.substring(0, 150) + '...';

                return (
                  <div
                    key={index}
                    className="bg-white border border-gray-200 rounded-lg shadow-sm p-6"
                  >
                    <div className="mb-4">
                      <h3 className="text-xl font-semibold text-gray-900 mb-2">
                        {title}
                      </h3>
                      <div className="flex items-center gap-4 text-sm text-gray-600">
                        <span className="font-medium">Path:</span>
                        <span className="text-gray-500">{path}</span>
                        <span className="ml-auto bg-green-100 text-green-800 px-3 py-1 rounded font-medium">
                          {matchPercentage}% match
                        </span>
                      </div>
                    </div>

                    <div className="mt-4">
                      <button
                        onClick={() => toggleHtmlView(index)}
                        className="text-sm text-blue-600 hover:text-blue-800 font-medium flex items-center gap-1 transition-colors"
                      >
                        <span className="font-mono">{isExpanded ? '<> View HTML ^' : '<> View HTML'}</span>
                      </button>
                      
                      {isExpanded && (
                        <div className="mt-3 bg-gray-50 border border-gray-200 rounded p-4 overflow-x-auto">
                          <pre className="text-xs text-gray-700 whitespace-pre-wrap font-mono">
                            <code>{result.html || result.text}</code>
                          </pre>
                        </div>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {!loading && results.length === 0 && !error && (
          <div className="text-center text-gray-500 py-12">
            <p>Enter a URL and search query to get started</p>
          </div>
        )}
      </div>
    </div>
  );
}
