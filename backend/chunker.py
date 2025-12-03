from transformers import AutoTokenizer
from typing import List, Dict, Optional


tokenizer = AutoTokenizer.from_pretrained('bert-base-uncased')


def tokenize_and_chunk(text: str, max_tokens: int = 500, html_elements: Optional[List[Dict]] = None) -> List[Dict]:
    if not text.strip():
        return []
    
    if html_elements and len(html_elements) > 0:
        chunks = []
        for html_elem in html_elements:
            elem_text = html_elem['text']
            if not elem_text.strip():
                continue
            
            elem_tokens = tokenizer.encode(elem_text, add_special_tokens=False)
            token_count = len(elem_tokens)
            
            if token_count > max_tokens:
                sentences = [s.strip() for s in elem_text.split('. ') if s.strip()]
                current_chunk = []
                current_tokens = 0
                
                for sentence in sentences:
                    sent_tokens = tokenizer.encode(sentence, add_special_tokens=False)
                    sent_token_count = len(sent_tokens)
                    
                    if current_tokens + sent_token_count > max_tokens and current_chunk:
                        chunk_text = '. '.join(current_chunk)
                        chunks.append({
                            'text': chunk_text,
                            'token_count': current_tokens,
                            'html': html_elem['html'],
                            'tag': html_elem.get('tag', 'div'),
                            'title': html_elem['text'][:200] if html_elem.get('tag', '').startswith('h') else None
                        })
                        current_chunk = [sentence]
                        current_tokens = sent_token_count
                    else:
                        current_chunk.append(sentence)
                        current_tokens += sent_token_count
                
                if current_chunk:
                    chunk_text = '. '.join(current_chunk)
                    chunks.append({
                        'text': chunk_text,
                        'token_count': current_tokens,
                        'html': html_elem['html'],
                        'tag': html_elem.get('tag', 'div'),
                        'title': html_elem['text'][:200] if html_elem.get('tag', '').startswith('h') else None
                    })
            else:
                chunks.append({
                    'text': elem_text,
                    'token_count': token_count,
                    'html': html_elem['html'],
                    'tag': html_elem.get('tag', 'div'),
                    'title': html_elem['text'][:200] if html_elem.get('tag', '').startswith('h') else None
                })
        
        for chunk in chunks:
            if 'title' not in chunk or not chunk.get('title'):
                first_sentence = chunk['text'].split('.')[0].strip()
                if len(first_sentence) > 20:
                    chunk['title'] = first_sentence[:200]
                else:
                    chunk['title'] = chunk['text'][:200].replace('\n', ' ').strip()
        
        return chunks
    
    chunk_size = min(max_tokens, 300)
    
    paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
    if not paragraphs:
        paragraphs = [p.strip() for p in text.split('\n') if p.strip()]
    if not paragraphs:
        paragraphs = [p.strip() for p in text.split('. ') if p.strip()]
    if not paragraphs:
        paragraphs = [text]
    
    chunks = []
    current_chunk = []
    current_tokens = 0
    
    for paragraph in paragraphs:
        sentences = [s.strip() for s in paragraph.split('. ') if s.strip()]
        if not sentences:
            sentences = [paragraph]
        
        for sentence in sentences:
            if not sentence.strip():
                continue
                
            sentence_tokens = tokenizer.encode(sentence, add_special_tokens=False)
            sentence_token_count = len(sentence_tokens)
            
            if sentence_token_count > chunk_size:
                if current_chunk:
                    chunk_text = '. '.join(current_chunk)
                    chunks.append({
                        'text': chunk_text,
                        'token_count': current_tokens
                    })
                    current_chunk = []
                    current_tokens = 0
                
                words = sentence.split()
                word_chunk = []
                word_tokens = 0
                
                for word in words:
                    word_token_count = len(tokenizer.encode(word, add_special_tokens=False))
                    if word_tokens + word_token_count > chunk_size and word_chunk:
                        chunk_text = ' '.join(word_chunk)
                        chunks.append({
                            'text': chunk_text,
                            'token_count': word_tokens
                        })
                        word_chunk = [word]
                        word_tokens = word_token_count
                    else:
                        word_chunk.append(word)
                        word_tokens += word_token_count
                
                if word_chunk:
                    chunk_text = ' '.join(word_chunk)
                    chunks.append({
                        'text': chunk_text,
                        'token_count': word_tokens
                    })
                continue
            
            if current_tokens + sentence_token_count > chunk_size:
                if current_chunk:
                    chunk_text = '. '.join(current_chunk)
                    chunks.append({
                        'text': chunk_text,
                        'token_count': current_tokens
                    })
                current_chunk = [sentence]
                current_tokens = sentence_token_count
            else:
                current_chunk.append(sentence)
                current_tokens += sentence_token_count
    
    if current_chunk:
        chunk_text = '. '.join(current_chunk)
        chunks.append({
            'text': chunk_text,
            'token_count': current_tokens
        })
    
    for chunk in chunks:
        if 'title' not in chunk:
            first_sentence = chunk['text'].split('.')[0].strip()
            if len(first_sentence) > 20:
                chunk['title'] = first_sentence[:200]
            else:
                chunk['title'] = chunk['text'][:200].replace('\n', ' ').strip()
        if 'html' not in chunk:
            chunk['html'] = f'<div class="et_pb_text_inner"><p>{chunk["text"][:500]}</p></div>'
    
    return chunks

