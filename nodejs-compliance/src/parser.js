/**
 * Document Parser - Extracts sections, definitions, and metadata
 */

import { logger } from './logger.js';

export class DocumentParser {
    constructor() {
        // Patterns for Indian legislation
        this.sectionPatterns = [
            /^(Section\s+\d+[A-Z]*\.?\s*)/i,
            /^(\d+\.\s+)/,
            /^(CHAPTER\s+[IVXLCDM]+)/i,
            /^(PART\s+[IVXLCDM]+)/i,
            /^(Rule\s+\d+)/i,
            /^(Article\s+\d+)/i
        ];
        
        this.definitionPatterns = [
            /"([^"]+)"\s+means\s+([^.;]+[.;])/gi,
            /\([\da-z]+\)\s*"([^"]+)"\s+means\s+([^.;]+[.;])/gi
        ];
    }

    parseDocument(content, filename) {
        logger.info(`Parsing document: ${filename}`);
        
        return {
            metadata: this.extractMetadata(content, filename),
            sections: this.extractSections(content),
            definitions: this.extractDefinitions(content)
        };
    }

    extractMetadata(content, filename) {
        const metadata = {
            document_name: this.cleanFilename(filename),
            authority: this.extractAuthority(content),
            category: this.inferCategory(content, filename),
            version: null,
            keywords: this.extractKeywords(content),
            publication_date: this.extractDate(content),
            commencement_date: null
        };
        
        return metadata;
    }

    extractSections(content) {
        const sections = [];
        const lines = content.split('\n');
        let currentSection = null;
        let sectionContent = [];
        let sectionCounter = 0;

        for (const line of lines) {
            const trimmed = line.trim();
            if (!trimmed) continue;

            const sectionMatch = this.isSectionHeader(trimmed);
            
            if (sectionMatch) {
                if (currentSection) {
                    currentSection.content = sectionContent.join('\n').trim();
                    if (currentSection.content) {
                        sections.push(currentSection);
                    }
                }

                sectionCounter++;
                currentSection = {
                    section_id: sectionMatch.id || `section_${sectionCounter}`,
                    section_title: sectionMatch.title || trimmed,
                    content: '',
                    requirements: this.extractRequirements(trimmed),
                    penalties: this.extractPenalties(trimmed),
                    notification_rules: null,
                    applicable_entities: null,
                    effective_date: null,
                    keywords: null
                };
                sectionContent = [];
            } else if (currentSection) {
                sectionContent.push(trimmed);
            }
        }

        if (currentSection) {
            currentSection.content = sectionContent.join('\n').trim();
            if (currentSection.content) {
                sections.push(currentSection);
            }
        }

        return sections;
    }

    isSectionHeader(line) {
        for (const pattern of this.sectionPatterns) {
            const match = line.match(pattern);
            if (match) {
                const id = match[1].trim();
                const title = line.substring(match[0].length).trim();
                return { id, title: title || line };
            }
        }
        return null;
    }

    extractDefinitions(content) {
        const definitions = [];
        const seen = new Set();

        for (const pattern of this.definitionPatterns) {
            let match;
            while ((match = pattern.exec(content)) !== null) {
                const term = match[1].trim();
                const definition = match[2].trim();
                
                if (!seen.has(term.toLowerCase()) && term.length > 1) {
                    seen.add(term.toLowerCase());
                    definitions.push({
                        term,
                        definition,
                        section_reference: null,
                        keywords: this.extractKeywords(definition)
                    });
                }
            }
        }

        return definitions;
    }

    extractKeywords(text) {
        if (!text) return null;
        
        const words = text.toLowerCase()
            .replace(/[^a-z\s]/g, ' ')
            .split(/\s+/)
            .filter(word => word.length > 3)
            .filter(word => !this.isStopWord(word));
        
        const unique = [...new Set(words)];
        return unique.slice(0, 20).join(', ');
    }

    isStopWord(word) {
        const stopWords = new Set([
            'the', 'and', 'for', 'are', 'but', 'not', 'you', 'all', 'can', 'had',
            'her', 'was', 'one', 'our', 'out', 'day', 'get', 'has', 'him', 'his',
            'how', 'man', 'new', 'now', 'old', 'see', 'two', 'way', 'who', 'boy',
            'did', 'its', 'let', 'put', 'say', 'she', 'too', 'use', 'that', 'with',
            'have', 'this', 'will', 'your', 'from', 'they', 'know', 'want', 'been',
            'good', 'much', 'some', 'time', 'very', 'when', 'come', 'here', 'just',
            'like', 'long', 'make', 'many', 'over', 'such', 'take', 'than', 'them',
            'well', 'were', 'what', 'year', 'work', 'said', 'each', 'which', 'their',
            'would', 'there', 'could', 'other', 'after', 'first', 'never', 'these',
            'think', 'where', 'being', 'every', 'great', 'might', 'shall', 'still',
            'those', 'under', 'while'
        ]);
        return stopWords.has(word);
    }

    extractAuthority(content) {
        const match = content.match(/(?:issued by|published by|authority[:\s]+)([^\n]+)/i);
        return match ? match[1].trim() : null;
    }

    extractDate(content) {
        const match = content.match(/(\d{1,2}[/-]\d{1,2}[/-]\d{4})/);
        if (match) {
            try {
                const parts = match[1].split(/[/-]/);
                const date = new Date(parts[2], parts[1] - 1, parts[0]);
                return date.toISOString().split('T')[0];
            } catch (e) {
                return null;
            }
        }
        return null;
    }

    extractRequirements(text) {
        return /shall|must|required|mandatory/i.test(text) ? text : null;
    }

    extractPenalties(text) {
        return /penalty|fine|punishment|imprisonment/i.test(text) ? text : null;
    }

    inferCategory(content, filename) {
        const lower = (content + filename).toLowerCase();
        
        if (lower.includes('act')) return 'Act';
        if (lower.includes('regulation')) return 'Regulation';
        if (lower.includes('rule')) return 'Rule';
        if (lower.includes('policy')) return 'Policy';
        if (lower.includes('guideline')) return 'Guideline';
        if (lower.includes('circular')) return 'Circular';
        if (lower.includes('order')) return 'Order';
        if (lower.includes('notification')) return 'Notification';
        
        return 'Document';
    }

    cleanFilename(filename) {
        return filename
            .replace(/\.[^/.]+$/, '')
            .replace(/[_-]/g, ' ')
            .replace(/\s+/g, ' ')
            .trim();
    }
}

export default DocumentParser;
