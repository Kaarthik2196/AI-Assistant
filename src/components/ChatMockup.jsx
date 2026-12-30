import React, { useState, useEffect, useRef, useCallback } from 'react';
import { FiPlus, FiMic, FiSend, FiImage, FiFileText, FiX, FiSquare, FiCopy, FiCheck, FiSearch } from 'react-icons/fi';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import rehypeRaw from 'rehype-raw';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { vscDarkPlus } from 'react-syntax-highlighter/dist/esm/styles/prism';
import DeepResearchReport, { DeepResearchProgress } from './DeepResearchReport';
import { getApiUrl } from '../config/api';

// ── Reusable code block with copy button ─────────────────────────────────
const CodeBlock = ({ language, children }) => {
    const [codeCopied, setCodeCopied] = useState(false);
    const codeText = String(children).replace(/\n$/, '');

    const handleCodeCopy = () => {
        navigator.clipboard.writeText(codeText);
        setCodeCopied(true);
        setTimeout(() => setCodeCopied(false), 2000);
    };

    return (
        <div style={{ position: 'relative', margin: '10px 0' }}>
            <button
                onClick={handleCodeCopy}
                title={codeCopied ? 'Copied!' : 'Copy code'}
                style={{
                    position: 'absolute',
                    top: '8px',
                    right: '8px',
                    zIndex: 10,
                    display: 'flex',
                    alignItems: 'center',
                    gap: '4px',
                    padding: '4px 9px',
                    backgroundColor: codeCopied ? 'rgba(34,197,94,0.15)' : 'rgba(255,255,255,0.08)',
                    border: `1px solid ${codeCopied ? 'rgba(34,197,94,0.35)' : 'rgba(255,255,255,0.15)'}`,
                    borderRadius: '6px',
                    color: codeCopied ? '#22c55e' : '#94a3b8',
                    fontSize: '0.72rem',
                    fontWeight: '500',
                    cursor: 'pointer',
                    transition: 'all 0.2s',
                    letterSpacing: '0.3px',
                }}
                onMouseEnter={e => { if (!codeCopied) e.currentTarget.style.backgroundColor = 'rgba(255,255,255,0.14)'; }}
                onMouseLeave={e => { if (!codeCopied) e.currentTarget.style.backgroundColor = 'rgba(255,255,255,0.08)'; }}
            >
                {codeCopied ? <FiCheck size={11} /> : <FiCopy size={11} />}
                {codeCopied ? 'Copied!' : 'Copy'}
            </button>
            <SyntaxHighlighter
                style={vscDarkPlus}
                language={language}
                PreTag="div"
                customStyle={{ borderRadius: '8px', margin: 0, paddingTop: '2.2rem' }}
            >
                {codeText}
            </SyntaxHighlighter>
        </div>
    );
};

const LineByLineStreamer = ({ content, onComplete }) => {
    const [displayedText, setDisplayedText] = React.useState('');

    React.useEffect(() => {
        const lines = content.split('\n');
        let currentLine = 0;
        setDisplayedText(lines[0] || '');

        if (lines.length <= 1) {
            if (onComplete) onComplete();
            return;
        }

        const timer = setInterval(() => {
            currentLine++;
            if (currentLine < lines.length) {
                setDisplayedText(prev => prev + '\n' + lines[currentLine]);
            } else {
                clearInterval(timer);
                if (onComplete) onComplete();
            }
        }, 5); // 5ms per line reveal for much faster text display

        return () => clearInterval(timer);
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [content]);

    return (
        <div className="markdown-body" style={{ color: '#f8fafc', fontSize: '1rem', lineHeight: '1.6', textAlign: 'left' }}>
            <ReactMarkdown
                remarkPlugins={[remarkGfm]}
                rehypePlugins={[rehypeRaw]}
                components={{
                    code({ inline, className, children, ...props }) {
                        const match = /language-(\w+)/.exec(className || '');
                        return !inline && match ? (
                            <CodeBlock language={match[1]}>{children}</CodeBlock>
                        ) : (
                            <code className={className} style={{ backgroundColor: 'rgba(255,255,255,0.1)', padding: '2px 4px', borderRadius: '4px' }} {...props}>
                                {children}
                            </code>
                        );
                    }
                }}
            >
                {displayedText}
            </ReactMarkdown>
        </div>
    );
};

const PromptToolbar = ({
    inputValue,
    setInputValue,
    handleSend,
    isListening,
    toggleListening,
    uploadedFiles,
    setUploadedFiles,
    loading,
    handleStop,
    isDeepResearch,
    setIsDeepResearch,
    onSearchSubmit,
    textareaRef,
    chatMode,      // 'ai' | 'search'
}) => {
    const [showAttachMenu, setShowAttachMenu] = useState(false);
    const [isDragging, setIsDragging] = useState(false);
    const imageInputRef = useRef(null);
    const pdfInputRef = useRef(null);

    const toggleAttachMenu = () => {
        setShowAttachMenu(!showAttachMenu);
    };

    const handleFileSelect = (e) => {
        const files = Array.from(e.target.files);
        if (files.length > 0) {
            const newFiles = files.map(file => ({
                file,
                type: file.type.includes('image') ? 'image' : 'pdf',
                preview: file.type.includes('image') ? URL.createObjectURL(file) : null,
                name: file.name
            }));
            setUploadedFiles(prev => [...prev, ...newFiles]);
            setShowAttachMenu(false);
        }
    };

    const handleDragOver = (e) => {
        e.preventDefault();
        setIsDragging(true);
    };

    const handleDragLeave = (e) => {
        e.preventDefault();
        setIsDragging(false);
    };

    const handleDrop = (e) => {
        e.preventDefault();
        setIsDragging(false);

        const files = Array.from(e.dataTransfer.files);
        const validFiles = files.filter(file => file.type.startsWith('image/') || file.type === 'application/pdf');

        if (validFiles.length > 0) {
            const newFiles = validFiles.map(file => ({
                file,
                type: file.type.includes('image') ? 'image' : 'pdf',
                preview: file.type.includes('image') ? URL.createObjectURL(file) : null,
                name: file.name
            }));
            setUploadedFiles(prev => [...prev, ...newFiles]);
        }
    };

    const removeFile = (index) => {
        setUploadedFiles(prev => prev.filter((_, i) => i !== index));
    };

    const containerStyle = {
        backgroundColor: 'rgba(30, 41, 59, 0.4)',
        backdropFilter: 'blur(12px)',
        color: '#f8fafc',
        borderRadius: '32px',
        padding: '20px',
        paddingBottom: '20px',//Restored to normal padding to avoid huge bottom gap
        position: 'relative',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'flex-start',
        width: '100%',
        boxShadow: isDragging ? '0 0 0 2px #d946ef, 0 8px 32px rgba(0, 0, 0, 0.3)' : '0 8px 32px rgba(0, 0, 0, 0.3)',
        margin: '0 auto',
        border: '1px solid rgba(255, 255, 255, 0.1)',
        minHeight: '120px' // Increased min-height slightly
    };

    const inputStyle = {
        backgroundColor: 'transparent',
        border: 'none',
        color: '#f8fafc',
        width: '100%',
        fontSize: '1.05rem',
        outline: 'none',
        resize: 'none',
        fontFamily: 'inherit',
        paddingLeft: '0px',
        paddingRight: '100px',
        paddingTop: '0px',
        paddingBottom: '20px', // Prevent overlap with absolute bottom icons
        height: 'auto',
        minHeight: '52px',
        marginTop: '0px',
        lineHeight: '1.5'
    };

    const buttonsWrapperStyle = {
        position: 'absolute',
        bottom: '12px',
        right: '16px',
        display: 'flex',
        alignItems: 'center',
        gap: '8px',
        zIndex: 10
    };

    const controlButtonStyle = {
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        cursor: 'pointer',
        color: '#d7d7d7af',
        width: '40px',
        height: '40px',
        borderRadius: '50%',
        background: 'rgba(255, 255, 255, 0)'
    };

    const micButtonStyle = {
        ...controlButtonStyle,
        color: isListening ? '#ef4444' : '#94a3b8',
        backgroundColor: isListening ? 'rgba(255, 0, 0, 0.21)' : 'rgba(255, 255, 255, 0.05)',
    };

    const sendButtonStyle = {
        ...controlButtonStyle,
        color: inputValue.trim() || uploadedFiles.length > 0 || loading ? '#ffffff' : '#64748b',
        backgroundColor: loading ? '#ef4444' : (inputValue.trim() || uploadedFiles.length > 0 ? '#4651efff' : 'rgba(255, 255, 255, 0.05)'),
        boxShadow: (inputValue.trim() || uploadedFiles.length > 0) && !loading ? '0 0 15px rgba(217, 70, 239, 0.4)' : 'none'
    };

    const handleKeyDown = (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            if (chatMode === 'search') {
                onSearchSubmit(inputValue);
            } else {
                handleSend();
            }
        }
    };

    // ── SEARCH MODE RENDER ─────────────────────────────────────────────────
    if (chatMode === 'search') {
        return (
            <div style={{
                ...containerStyle,
                borderColor: 'rgba(217,70,239,0.25)',
                boxShadow: '0 8px 32px rgba(0,0,0,0.3), 0 0 0 1px rgba(217,70,239,0.1)',
            }}>
                <textarea
                    className="prompt-textarea"
                    style={{
                        ...inputStyle,
                        minHeight: '52px',
                        maxHeight: '200px',
                        overflowY: 'auto',
                        paddingRight: '60px',
                    }}
                    ref={(element) => {
                        if (textareaRef) textareaRef.current = element;
                        if (element) {
                            element.style.height = '52px';
                            element.style.height = Math.min(element.scrollHeight, 200) + 'px';
                        }
                    }}
                    placeholder="Search the Web"
                    value={inputValue}
                    onChange={(e) => setInputValue(e.target.value)}
                    onKeyDown={handleKeyDown}
                />
                {/* Search submit button — right corner */}
                <div style={buttonsWrapperStyle}>
                    <div
                        id="search-submit-btn"
                        onClick={() => onSearchSubmit(inputValue)}
                        title="Search the web"
                        style={{
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            cursor: inputValue.trim() ? 'pointer' : 'default',
                            width: '42px',
                            height: '42px',
                            borderRadius: '50%',
                            background: inputValue.trim()
                                ? 'linear-gradient(135deg, #d946ef, #8b5cf6)'
                                : 'rgba(255,255,255,0.05)',
                            color: inputValue.trim() ? '#fff' : '#64748b',
                            boxShadow: inputValue.trim() ? '0 0 18px rgba(217,70,239,0.4)' : 'none',
                            transition: 'all 0.25s ease',
                            border: 'none',
                        }}
                    >
                        <FiSearch size={18} />
                    </div>
                </div>
            </div>
        );
    }

    // ── AI MODE RENDER ─────────────────────────────────────────────────────
    return (
        <div
            style={containerStyle}
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onDrop={handleDrop}
        >
            {/* Thumbnails Display */}
            {uploadedFiles.length > 0 && (
                <div style={{ display: 'flex', gap: '10px', marginBottom: '10px', flexWrap: 'wrap', width: '100%' }}>
                    {uploadedFiles.map((file, index) => (
                        <div key={index} style={{ position: 'relative', width: '60px', height: '60px', borderRadius: '12px', overflow: 'hidden', backgroundColor: 'rgba(0,0,0,0.3)', border: '1px solid rgba(255,255,255,0.1)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                            {file.type === 'image' ? (
                                <img src={file.preview} alt="preview" style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
                            ) : (
                                <FiFileText size={24} color="#d946ef" />
                            )}
                            <div
                                onClick={() => removeFile(index)}
                                style={{
                                    position: 'absolute',
                                    top: '2px',
                                    right: '2px',
                                    background: 'rgba(0,0,0,0.6)',
                                    borderRadius: '50%',
                                    width: '16px',
                                    height: '16px',
                                    display: 'flex',
                                    alignItems: 'center',
                                    justifyContent: 'center',
                                    cursor: 'pointer'
                                }}
                            >
                                <FiX size={10} color="white" />
                            </div>
                        </div>
                    ))}
                </div>
            )}

            {/* Plus icon on the bottom left — AI mode only */}
            <div
                style={{ ...controlButtonStyle, position: 'absolute', left: '16px', bottom: '12px' }}
                onClick={toggleAttachMenu}
                title="Attach file"
            >
                <FiPlus size={20} style={{ transform: showAttachMenu ? 'rotate(45deg)' : 'rotate(0deg)', transition: 'transform 0.2s' }} />
            </div>



            {/* Attachment Menu */}
            {showAttachMenu && (
                <div
                    style={{
                        position: 'absolute',
                        bottom: '70px',
                        left: '16px',
                        backgroundColor: '#1e293b',
                        borderRadius: '16px',
                        padding: '8px',
                        display: 'flex',
                        flexDirection: 'column',
                        gap: '8px',
                        boxShadow: '0 10px 25px -5px rgba(0, 0, 0, 0.5)',
                        border: '1px solid rgba(255, 255, 255, 0.1)',
                        zIndex: 20,
                        minWidth: '180px',
                    }}
                >
                    <div
                        style={{
                            display: 'flex',
                            alignItems: 'center',
                            gap: '12px',
                            padding: '12px',
                            cursor: 'pointer',
                            borderRadius: '12px',
                            color: '#e2e8f0',
                            fontSize: '0.95rem'
                        }}
                        className="attach-option"
                        onClick={() => imageInputRef.current?.click()}
                    >
                        <div style={{ padding: '6px', background: 'rgba(6, 182, 212, 0.1)', borderRadius: '8px', display: 'flex' }}>
                            <FiImage size={18} color="#06b6d4" />
                        </div>
                        <span>Upload Image</span>
                    </div>
                    <div
                        style={{
                            display: 'flex',
                            alignItems: 'center',
                            gap: '12px',
                            padding: '12px',
                            cursor: 'pointer',
                            borderRadius: '12px',
                            color: '#e2e8f0',
                            fontSize: '0.95rem'
                        }}
                        className="attach-option"
                        onClick={() => pdfInputRef.current?.click()}
                    >
                        <div style={{ padding: '6px', background: 'rgba(239, 68, 68, 0.1)', borderRadius: '8px', display: 'flex' }}>
                            <FiFileText size={18} color="#ef4444" />
                        </div>
                        <span>Upload PDF</span>
                    </div>
                </div>
            )}

            {/* Hidden File Inputs */}
            <input
                type="file"
                ref={imageInputRef}
                style={{ display: 'none' }}
                accept="image/*"
                onChange={(e) => handleFileSelect(e, 'image')}
            />
            <input
                type="file"
                ref={pdfInputRef}
                style={{ display: 'none' }}
                accept=".pdf"
                onChange={(e) => handleFileSelect(e, 'pdf')}
            />

            <textarea
                className="prompt-textarea"
                style={{
                    ...inputStyle,
                    minHeight: '52px',
                    maxHeight: '200px',
                    overflowY: 'auto'
                }}
                ref={(element) => {
                    if (textareaRef) textareaRef.current = element;
                    if (element) {
                        element.style.height = '52px';
                        const scrollHeight = element.scrollHeight;
                        element.style.height = Math.min(scrollHeight, 200) + 'px';
                    }
                }}
                placeholder="Ask Xyros anything"
                value={inputValue}
                onChange={(e) => setInputValue(e.target.value)}
                onKeyDown={handleKeyDown}
            />



            <div style={buttonsWrapperStyle}>
                {/* Mic — AI mode */}
                <div
                    style={micButtonStyle}
                    onClick={toggleListening}
                    title={isListening ? 'Stop listening' : 'Start voice input (auto-detects language)'}
                >
                    <FiMic size={20} />
                </div>

                {/* Deep Research button — moved from left to right toolbar */}
                <button
                    id="deep-research-toggle"
                    onClick={() => setIsDeepResearch(v => !v)}
                    title={isDeepResearch ? 'Switch to normal chat' : 'Activate Deep Research mode'}
                    style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: '5px',
                        padding: '5px 11px',
                        borderRadius: '20px',
                        border: isDeepResearch
                            ? '1px solid rgba(245,158,11,0.6)'
                            : '1px solid rgba(255,255,255,0.12)',
                        background: isDeepResearch
                            ? 'linear-gradient(135deg, rgba(245,158,11,0.15), rgba(217,70,239,0.1))'
                            : 'rgba(255,255,255,0.04)',
                        color: isDeepResearch ? '#f59e0b' : '#64748b',
                        fontSize: '0.78rem',
                        fontWeight: isDeepResearch ? '700' : '500',
                        cursor: 'pointer',
                        boxShadow: isDeepResearch ? '0 0 12px rgba(245,158,11,0.25)' : 'none',
                        transition: 'all 0.25s',
                        letterSpacing: '0.2px',
                        height: '40px',
                    }}
                >
                    <span style={{ fontSize: '0.85rem' }}>🔬</span>
                    {isDeepResearch ? 'Deep Research ON' : 'Deep Research'}
                </button>

                <div
                    style={sendButtonStyle}
                    onClick={loading ? handleStop : handleSend}
                    title={loading ? 'Stop generation' : (isDeepResearch ? 'Start deep research' : 'Send message')}
                >
                    {loading ? <FiSquare size={16} fill="white" /> : isDeepResearch ? <span style={{ fontSize: '1rem' }}>🔬</span> : <FiSend size={18} />}
                </div>
            </div>
        </div>
    );
};


// ── Typeahead suggestion dropdown component ───────────────────────────────
const SuggestionDropdown = ({ suggestions, onSelect, onClose }) => {
    const [activeIndex, setActiveIndex] = React.useState(-1);

    React.useEffect(() => {
        const handler = (e) => {
            if (e.key === 'Escape') onClose();
            if (e.key === 'ArrowDown') setActiveIndex(i => Math.min(i + 1, suggestions.length - 1));
            if (e.key === 'ArrowUp')   setActiveIndex(i => Math.max(i - 1, 0));
            if (e.key === 'Enter' && activeIndex >= 0) {
                onSelect(suggestions[activeIndex]);
            }
        };
        window.addEventListener('keydown', handler);
        return () => window.removeEventListener('keydown', handler);
    }, [activeIndex, suggestions, onSelect, onClose]);

    return (
        <div style={{
            position: 'absolute',
            bottom: '100%',
            left: 0,
            right: 0,
            marginBottom: '8px',
            backgroundColor: 'rgba(15, 23, 42, 0.97)',
            border: '1px solid rgba(217, 70, 239, 0.25)',
            borderRadius: '16px',
            boxShadow: '0 -8px 32px rgba(0,0,0,0.4), 0 0 0 1px rgba(217,70,239,0.08)',
            backdropFilter: 'blur(16px)',
            overflow: 'hidden',
            zIndex: 100,
        }}>
            <div style={{
                padding: '8px 14px 4px',
                fontSize: '0.7rem',
                color: '#d946ef',
                fontWeight: '700',
                letterSpacing: '0.8px',
                textTransform: 'uppercase',
                display: 'flex',
                alignItems: 'center',
                gap: '6px',
                borderBottom: '1px solid rgba(255,255,255,0.05)',
                paddingBottom: '8px',
            }}>
                <FiSearch size={11} /> Web Suggestions
            </div>
            {suggestions.map((s, i) => (
                <div
                    key={i}
                    onClick={() => onSelect(s)}
                    style={{
                        padding: '10px 16px',
                        fontSize: '0.88rem',
                        color: i === activeIndex ? '#f1f5f9' : '#94a3b8',
                        backgroundColor: i === activeIndex ? 'rgba(217,70,239,0.1)' : 'transparent',
                        cursor: 'pointer',
                        borderLeft: i === activeIndex ? '2px solid #d946ef' : '2px solid transparent',
                        transition: 'all 0.12s ease',
                        whiteSpace: 'nowrap',
                        overflow: 'hidden',
                        textOverflow: 'ellipsis',
                        display: 'flex',
                        alignItems: 'center',
                        gap: '10px',
                    }}
                    onMouseEnter={() => setActiveIndex(i)}
                    onMouseLeave={() => setActiveIndex(-1)}
                >
                    <FiSearch size={13} style={{ flexShrink: 0, opacity: 0.5 }} />
                    <span style={{ overflow: 'hidden', textOverflow: 'ellipsis' }}>{s}</span>
                </div>
            ))}
        </div>
    );
};


const ChatMockup = ({ setPromptHistory, selectedPromptObj }) => {
    const [messages, setMessages] = useState([]);
    const [inputValue, setInputValue] = useState('');
    const [uploadedFiles, setUploadedFiles] = useState([]);
    const [loading, setLoading] = useState(false);
    const [isListening, setIsListening] = useState(false);
    const [hasStarted, setHasStarted] = useState(false);
    const [isDeepResearch, setIsDeepResearch] = useState(false);
    const [deepResearchStage, setDeepResearchStage] = useState('planning');
    const [deepResearchQuota, setDeepResearchQuota] = useState(null);
    // ── Mode toggle: 'ai' | 'search' ────────────────────────────────────────
    const [chatMode, setChatMode] = useState('ai');
    // ── Search / typeahead state ─────────────────────────────────────────────
    const [suggestions, setSuggestions] = useState([]);
    const [showSuggestions, setShowSuggestions] = useState(false);
    const searchDebounceRef = useRef(null);
    const textareaRef = useRef(null);
    // ─────────────────────────────────────────────────────────────────────────
    const messagesEndRef = useRef(null);
    const recognitionRef = useRef(null);
    const abortControllerRef = useRef(null);
    const [copiedIndex, setCopiedIndex] = useState(null);

    const handleCopy = (text, index) => {
        navigator.clipboard.writeText(text);
        setCopiedIndex(index);
        setTimeout(() => setCopiedIndex(null), 2000);
    };

    useEffect(() => {
        if (selectedPromptObj && selectedPromptObj.prompt) {
            setMessages([
                { sender: 'user', content: selectedPromptObj.prompt, files: [] },
                { sender: 'ai', content: selectedPromptObj.response || 'No response available', animate: false }
            ]);
            if (!hasStarted) setHasStarted(true);
        } else if (selectedPromptObj && selectedPromptObj.text) {
            setInputValue(selectedPromptObj.text);
        }
    }, [selectedPromptObj, hasStarted]);

    useEffect(() => {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (SpeechRecognition) {
            const recognition = new SpeechRecognition();
            recognition.continuous = false;
            recognition.interimResults = false;
            // Empty string lets the browser auto-detect the spoken language
            // and transcribe directly in its native script (Tamil → தமிழ்,
            // Hindi → हिन्दी, Arabic → عربي, etc.)
            recognition.lang = '';

            recognition.onresult = async (event) => {
                const rawTranscript = event.results[0][0].transcript;
                try {
                    const response = await fetch(getApiUrl('/api/transliterate/'), {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ text: rawTranscript }),
                    });
                    const data = await response.json();
                    const finalText = data.native_text || rawTranscript;
                    setInputValue(prev => prev + (prev ? ' ' : '') + finalText);
                } catch (err) {
                    console.error("Transliteration error:", err);
                    setInputValue(prev => prev + (prev ? ' ' : '') + rawTranscript);
                }
                setIsListening(false);
            };

            recognition.onerror = (event) => {
                console.error("Speech recognition error", event.error);
                setIsListening(false);
            };

            recognition.onend = () => {
                setIsListening(false);
            };

            recognitionRef.current = recognition;
        }
    }, []);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    };

    useEffect(() => {
        scrollToBottom();
    }, [messages]);

    // ── Typeahead: debounced fetch on every keystroke ─────────────────────────
    useEffect(() => {
        if (searchDebounceRef.current) clearTimeout(searchDebounceRef.current);

        if (!inputValue || inputValue.trim().length < 2) {
            setSuggestions([]);
            setShowSuggestions(false);
            return;
        }

        searchDebounceRef.current = setTimeout(async () => {
            try {
                const userStr = localStorage.getItem('user');
                const userEmail = userStr ? (JSON.parse(userStr).email || '') : '';
                if (!userEmail) return;

                const url = getApiUrl(`/api/search/?q=${encodeURIComponent(inputValue.trim())}&type=suggest`);
                const res = await fetch(url);
                if (!res.ok) return;
                const data = await res.json();
                const fetched = data.suggestions || [];
                setSuggestions(fetched);
                // Always show suggestions if in search mode OR if there are results
                setShowSuggestions(fetched.length > 0);
            } catch (err) {
                console.error('[Search] Typeahead fetch error:', err);
            }
        }, 300);

        return () => clearTimeout(searchDebounceRef.current);
    }, [inputValue]);

    const handleSuggestionSelect = useCallback((text) => {
        setInputValue(text);
        setSuggestions([]);
        setShowSuggestions(false);
        textareaRef.current?.focus();
    }, []);

    // Immediate search submit (called by Search button or Enter in search mode)
    const handleSearchSubmit = useCallback(async (query) => {
        if (!query || query.trim().length < 2) return;
        try {
            const userStr = localStorage.getItem('user');
            const userEmail = userStr ? (JSON.parse(userStr).email || '') : '';
            if (!userEmail) return;
            const url = getApiUrl(`/api/search/?q=${encodeURIComponent(query.trim())}&type=full`);
            const res = await fetch(url);
            if (!res.ok) return;
            const data = await res.json();
            
            // Push search query and results to messages
            if (!hasStarted) setHasStarted(true);
            
            setMessages(prev => [
                ...prev,
                { sender: 'user', content: query, files: [] },
                {
                    sender: 'ai',
                    isWebSearchResult: true,
                    searchResults: data.results || [],
                    summary: data.summary || '',
                    query: data.query || query,
                    animate: false
                }
            ]);
            
            setInputValue('');
            setSuggestions([]);
            setShowSuggestions(false);
        } catch (err) {
            console.error('[Search] submit fetch error:', err);
        }
    }, [hasStarted]);

    // Switch mode and reset search state when toggling to AI
    const handleSetChatMode = useCallback((mode) => {
        setChatMode(mode);
        setSuggestions([]);
        setShowSuggestions(false);
        setInputValue('');
        setTimeout(() => textareaRef.current?.focus(), 50);
    }, []);

    const handleSend = async () => {
        if (!inputValue.trim() && uploadedFiles.length === 0) return;

        if (!hasStarted) setHasStarted(true);

        const userMsg = {
            sender: 'user',
            content: inputValue,
            files: uploadedFiles,
            isDeepResearch,
        };
        setMessages(prev => [...prev, userMsg]);

        const messageToSend = inputValue;
        setInputValue('');
        setUploadedFiles([]);
        setLoading(true);

        if (messageToSend.trim()) {
            // We'll push the full history object (with response) after the API call succeeds.
            // Pre-push done below after getting the response.
        }

        // ── Get user email ───────────────────────────────────────────────────
        let userEmail = '';
        const userStr = localStorage.getItem('user');
        if (userStr) {
            try {
                const userObj = JSON.parse(userStr);
                userEmail = userObj.email || '';
            } catch (e) {
                console.error("Error parsing user from localStorage:", e);
            }
        }

        // ── Deep Research path ───────────────────────────────────────────────
        if (isDeepResearch) {
            try {
                abortControllerRef.current = new AbortController();

                // Animate through research stages
                setDeepResearchStage('planning');
                const stageTimer1 = setTimeout(() => setDeepResearchStage('researching'), 3000);
                const stageTimer2 = setTimeout(() => setDeepResearchStage('synthesizing'), 12000);

                const response = await fetch(getApiUrl('/api/deep-research/'), {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ query: messageToSend, user_email: userEmail }),
                    signal: abortControllerRef.current.signal,
                });

                clearTimeout(stageTimer1);
                clearTimeout(stageTimer2);

                const data = await response.json();

                if (response.status === 429) {
                    // Rate limited
                    setMessages(prev => [...prev, {
                        sender: 'ai',
                        content: `**Deep Research limit reached.**\n\n${data.error}\n\nYou've used ${data.queries_used_today}/${data.daily_limit} queries today. Resets in 24 hours.`,
                        animate: true,
                        isDeepResearchError: true,
                        upgradeRequired: data.upgrade_required,
                    }]);
                    // Update local quota state
                    setDeepResearchQuota(prev => ({ ...prev, queries_remaining: 0 }));
                } else if (response.ok) {
                    // Update quota state from response
                    setDeepResearchQuota({
                        is_unlimited: data.is_unlimited,
                        queries_remaining: data.queries_remaining,
                        daily_limit: data.daily_limit,
                    });
                    setMessages(prev => [...prev, {
                        sender: 'ai',
                        content: data.report,
                        isDeepResearchResult: true,
                        deepResearchData: data,
                        animate: false,
                    }]);
                    // Push full record into history so replay works
                    if (messageToSend.trim()) {
                        setPromptHistory(prev => [{
                            prompt: messageToSend,
                            response: data.report,
                            model: 'deep-research',
                        }, ...prev]);
                    }
                } else {
                    const errMsg = data.error || 'Unknown error';
                    setMessages(prev => [...prev, {
                        sender: 'ai',
                        content: `**Deep Research failed:** ${errMsg}`,
                        animate: true,
                    }]);
                }
            } catch (error) {
                if (error.name === 'AbortError') {
                    setMessages(prev => [...prev, { sender: 'ai', content: 'Deep research stopped.', animate: true }]);
                } else {
                    setMessages(prev => [...prev, { sender: 'ai', content: 'Error: Could not connect to the server.', animate: true }]);
                }
            } finally {
                setLoading(false);
                abortControllerRef.current = null;
            }
            return;
        }

        // ── Standard chat path ───────────────────────────────────────────────
        try {
            abortControllerRef.current = new AbortController();

            let bodyData;
            let headersData = {};
            // model is always 'auto' — backend router decides between gemini-3.1-pro and gemini-3.8-flash
            const model = 'auto';

            if (userMsg.files && userMsg.files.length > 0) {
                const formData = new FormData();
                formData.append('message', messageToSend);
                formData.append('model', model);
                formData.append('user_email', userEmail);
                userMsg.files.forEach(fileObj => {
                    formData.append('documents', fileObj.file);
                });
                bodyData = formData;
            } else {
                bodyData = JSON.stringify({ message: messageToSend, model, user_email: userEmail });
                headersData = { 'Content-Type': 'application/json' };
            }

            const response = await fetch(getApiUrl('/api/chat/'), {
                method: 'POST',
                headers: headersData,
                body: bodyData,
                signal: abortControllerRef.current.signal,
            });

            const data = await response.json();
            console.log("Backend response:", data);

            let aiContent;
            if (response.ok) {
                if (data.response && typeof data.response === 'object') {
                    aiContent = `\`\`\`json\n${JSON.stringify(data.response, null, 2)}\n\`\`\``;
                } else {
                    aiContent = String(data.response || "No response received.");
                }
            } else {
                const errorMsg = data.error || "Unknown error occurred";
                aiContent = `Error: \n\`\`\`json\n${typeof errorMsg === 'object' ? JSON.stringify(errorMsg, null, 2) : errorMsg}\n\`\`\``;
            }

            setMessages(prev => [...prev, { sender: 'ai', content: aiContent, animate: true }]);

            // Push full {prompt, response, model} into history so replay shows the actual response
            if (response.ok && messageToSend.trim()) {
                setPromptHistory(prev => [{
                    prompt: messageToSend,
                    response: aiContent,
                    model: model,
                }, ...prev]);
            }

        } catch (error) {
            if (error.name === 'AbortError') {
                setMessages(prev => [...prev, { sender: 'ai', content: 'Generation stopped.', animate: true }]);
            } else {
                setMessages(prev => [...prev, { sender: 'ai', content: 'Error: Could not connect to the Python server. Ensure it is running.', animate: true }]);
                console.error("Connection Error:", error);
            }
        } finally {
            setLoading(false);
            abortControllerRef.current = null;
        }
    };

    const handleStop = () => {
        if (abortControllerRef.current) {
            abortControllerRef.current.abort();
            abortControllerRef.current = null;
            setLoading(false);
        }
    };

    const toggleListening = () => {
        const recognition = recognitionRef.current;
        if (!recognition) {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            if (!SpeechRecognition) {
                alert("Browser doesn't support Speech Recognition");
            }
            return;
        }

        if (isListening) {
            recognition.stop();
            setIsListening(false);
        } else {
            try {
                recognition.start();
                setIsListening(true);
            } catch (err) {
                console.error("Failed to start recognition:", err);
                setIsListening(false);
            }
        }
    };

    const chatContainerStyle = {
        width: '100%',
        maxWidth: 'none',
        margin: '0 auto',
        padding: '0 20px 0 20px',
        boxSizing: 'border-box',
        display: 'flex',
        flexDirection: 'column',
        height: 'calc(100vh - 80px)', // exactly 100vh minus 80px Navbar
        position: 'relative',
        overflow: 'hidden'
    };

    const messagesAreaStyle = {
        order: chatMode === 'search' ? 2 : 1,
        width: '90%',
        maxWidth: '1200px',
        margin: '0 auto',
        marginTop: chatMode === 'search' ? '20px' : '60px',
        flex: 1,
        overflowY: 'auto',
        marginBottom: '0',
        display: 'flex',
        flexDirection: 'column',
        gap: '20px',
        paddingRight: '10px',
        paddingTop: chatMode === 'search' ? '0px' : '40px',
        paddingBottom: '40px',
        opacity: hasStarted ? 1 : 0,
        transform: hasStarted ? 'translateY(0)' : 'translateY(20px)',
        WebkitMaskImage: hasStarted 
            ? (chatMode === 'search' ? 'none' : 'linear-gradient(to bottom, transparent 0%, black 5%, black 100%)') 
            : 'none',
        maskImage: hasStarted 
            ? (chatMode === 'search' ? 'none' : 'linear-gradient(to bottom, transparent 0%, black 5%, black 100%)') 
            : 'none'
    };

    const messageStyle = (isUser) => ({
        alignSelf: isUser ? 'flex-end' : 'flex-start',
        backgroundColor: isUser ? 'rgba(59, 130, 246, 0.2)' : 'rgba(255, 255, 255, 0.05)',
        border: isUser ? '1px solid rgba(59, 130, 246, 0.2)' : '1px solid rgba(255, 255, 255, 0.05)',
        color: '#f8fafc',
        padding: '14px 20px',
        borderRadius: isUser ? '20px 20px 4px 20px' : '20px 20px 20px 4px',
        maxWidth: '75%',
        lineHeight: '1.6',
        fontSize: '1rem',
        boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06)',
        textAlign: 'left'
    });

    const promptWrapperStyle = {
        order: chatMode === 'search' ? 1 : 2,
        width: '100%',
        maxWidth: '800px',
        margin: '0 auto',
        transform: chatMode === 'search'
            ? (hasStarted ? 'translateY(2vh)' : 'translateY(35vh)')
            : (hasStarted ? 'translateY(12px)' : 'translateY(-20vh)'),
        paddingBottom: '0',
        marginBottom: '0',
        transition: 'transform 0.6s cubic-bezier(0.16, 1, 0.3, 1)', 
        zIndex: 50,
        position: 'relative'
    };

    return (
        <div style={chatContainerStyle}>
            <div style={messagesAreaStyle} className="chat-scroll-area">
                {messages.map((msg, index) => {
                    const isUser = msg.sender === 'user';

                    if (!isUser) {
                        // ── Deep Research Result ───────────────────────────────────────
                        if (msg.isDeepResearchResult && msg.deepResearchData) {
                            return (
                                <div key={index} style={{
                                    display: 'block',
                                    width: '100%',
                                    padding: '1.5rem 0',
                                    borderBottom: '1px solid rgba(255,255,255,0.05)',
                                    animation: 'fadeIn 0.4s ease-out',
                                }}>
                                    <DeepResearchReport data={msg.deepResearchData} />
                                </div>
                            );
                        }

                        // ── Web Search Result ──────────────────────────────────────────
                        if (msg.isWebSearchResult) {
                            return (
                                <div key={index} style={{
                                    display: 'block',
                                    width: '100%',
                                    padding: '1.5rem 0',
                                    borderBottom: '1px solid rgba(255,255,255,0.05)',
                                    animation: 'fadeIn 0.4s ease-out',
                                }}>
                                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: '#3b82f6', fontWeight: '700', fontSize: '0.85rem', textTransform: 'uppercase', letterSpacing: '0.5px', marginBottom: '16px' }}>
                                        <FiSearch size={14} /> Web Search Results
                                    </div>
                                    
                                    {msg.summary && (
                                        <div className="markdown-body" style={{ color: '#f8fafc', fontSize: '1rem', lineHeight: '1.6', textAlign: 'left', marginBottom: '20px' }}>
                                            <ReactMarkdown remarkPlugins={[remarkGfm]} rehypePlugins={[rehypeRaw]}>
                                                {msg.summary}
                                            </ReactMarkdown>
                                        </div>
                                    )}

                                    {msg.searchResults && msg.searchResults.length > 0 && (
                                        <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                                            {msg.searchResults.map((res, i) => (
                                                <a key={i} href={res.url} target="_blank" rel="noopener noreferrer" style={{
                                                    display: 'block',
                                                    padding: '12px 16px',
                                                    backgroundColor: 'rgba(59, 130, 246, 0.05)',
                                                    border: '1px solid rgba(59, 130, 246, 0.2)',
                                                    borderRadius: '12px',
                                                    textDecoration: 'none',
                                                    transition: 'all 0.2s ease'
                                                }}
                                                onMouseOver={(e) => { e.currentTarget.style.backgroundColor = 'rgba(59, 130, 246, 0.1)'; e.currentTarget.style.transform = 'translateY(-2px)'; }}
                                                onMouseOut={(e) => { e.currentTarget.style.backgroundColor = 'rgba(59, 130, 246, 0.05)'; e.currentTarget.style.transform = 'translateY(0)'; }}
                                                >
                                                    <div style={{ color: '#60a5fa', fontWeight: '600', fontSize: '1.05rem', marginBottom: '4px' }}>{res.title}</div>
                                                    <div style={{ color: '#94a3b8', fontSize: '0.9rem', lineHeight: '1.4' }}>{res.snippet}</div>
                                                </a>
                                            ))}
                                        </div>
                                    )}
                                </div>
                            );
                        }

                        // ── Standard AI response ───────────────────────────────────────
                        return (
                            <div key={index} style={{ 
                                display: 'block', 
                                width: '100%', 
                                maxWidth: '100%', 
                                padding: '1.5rem 0', 
                                borderBottom: '1px solid rgba(255,255,255,0.05)',
                                animation: 'fadeIn 0.3s ease-out'
                            }}>
                                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '12px' }}>
                                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: '#d946ef', fontWeight: '700', fontSize: '0.85rem', textTransform: 'uppercase', letterSpacing: '0.5px' }}>
                                        <span style={{ display: 'inline-block', width: '6px', height: '6px', background: '#d946ef', borderRadius: '50%', boxShadow: '0 0 6px #d946ef' }}></span>
                                        Aura Assistant
                                    </div>
                                    <div 
                                        onClick={() => handleCopy(msg.content, index)}
                                        style={{
                                            cursor: 'pointer',
                                            color: '#94a3b8',
                                            padding: '6px',
                                            borderRadius: '50%',
                                            display: 'flex',
                                            alignItems: 'center',
                                            justifyContent: 'center',
                                            transition: 'background-color 0.2s',
                                        }}
                                        onMouseOver={(e) => e.currentTarget.style.backgroundColor = 'rgba(255, 255, 255, 0.1)'}
                                        onMouseOut={(e) => e.currentTarget.style.backgroundColor = 'transparent'}
                                        title="Copy response"
                                    >
                                        {copiedIndex === index ? <FiCheck size={16} color="#22c55e" /> : <FiCopy size={16} />}
                                    </div>
                                </div>
                                <div style={{ width: '100%', fontSize: '1rem', color: '#f8fafc', lineHeight: '1.6' }}>
                                    {msg.animate ? (
                                        <LineByLineStreamer 
                                            content={msg.content} 
                                            onComplete={() => {
                                                msg.animate = false;
                                            }}
                                        />
                                    ) : (
                                        <div className="markdown-body" style={{ color: '#f8fafc', fontSize: '1rem', lineHeight: '1.6', textAlign: 'left' }}>
                                            <ReactMarkdown
                                                remarkPlugins={[remarkGfm]}
                                                rehypePlugins={[rehypeRaw]}
                                                components={{
                                                    code({ inline, className, children, ...props }) {
                                                        const match = /language-(\w+)/.exec(className || '');
                                                        return !inline && match ? (
                                                            <CodeBlock language={match[1]}>{children}</CodeBlock>
                                                        ) : (
                                                            <code className={className} style={{ backgroundColor: 'rgba(255,255,255,0.1)', padding: '2px 4px', borderRadius: '4px' }} {...props}>
                                                                {children}
                                                            </code>
                                                        );
                                                    }
                                                }}
                                            >
                                                {msg.content}
                                            </ReactMarkdown>
                                        </div>
                                    )}
                                </div>
                            </div>
                        );
                    }

                    return (
                        <div key={index} style={{ display: 'flex', alignItems: 'center', alignSelf: 'flex-end', maxWidth: '85%', gap: '8px', margin: '0.5rem 0' }}>
                            <div 
                                onClick={() => handleCopy(msg.content, index)}
                                style={{
                                    cursor: 'pointer',
                                    color: '#94a3b8',
                                    padding: '6px',
                                    borderRadius: '50%',
                                    display: 'flex',
                                    alignItems: 'center',
                                    justifyContent: 'center',
                                    transition: 'background-color 0.2s',
                                }}
                                onMouseOver={(e) => e.currentTarget.style.backgroundColor = 'rgba(255, 255, 255, 0.1)'}
                                onMouseOut={(e) => e.currentTarget.style.backgroundColor = 'transparent'}
                                title="Copy prompt"
                            >
                                {copiedIndex === index ? <FiCheck size={16} color="#22c55e" /> : <FiCopy size={16} />}
                            </div>
                            <div style={{...messageStyle(true), alignSelf: 'auto', maxWidth: '100%'}}>
                                {msg.files && msg.files.map((file, fileIndex) => (
                                    <div key={fileIndex} style={{ marginBottom: '10px' }}>
                                        {file.type === 'image' ? (
                                            <img
                                                src={file.preview}
                                                alt={file.name}
                                                style={{
                                                    maxWidth: '100%',
                                                    maxHeight: '300px',
                                                    borderRadius: '12px',
                                                    display: 'block'
                                                }}
                                            />
                                        ) : (
                                            <div style={{
                                                display: 'flex',
                                                alignItems: 'center',
                                                gap: '12px',
                                                backgroundColor: 'rgba(255,255,255,0.1)',
                                                padding: '12px',
                                                borderRadius: '12px'
                                            }}>
                                                <FiFileText size={24} color="#d946ef" />
                                                <span style={{ fontSize: '0.9rem', color: '#e2e8f0' }}>{file.name}</span>
                                            </div>
                                        )}
                                    </div>
                                ))}
                                <div style={{ whiteSpace: 'pre-wrap', textAlign: 'left' }}>{msg.content}</div>
                            </div>
                        </div>
                    );
                })}
                {loading && (
                    isDeepResearch ? (
                        <div style={{ width: '100%', padding: '1rem 0', animation: 'fadeIn 0.3s ease-out' }}>
                            <DeepResearchProgress stage={deepResearchStage} />
                        </div>
                    ) : (
                        <div style={messageStyle(false)}>
                            <div style={{ display: 'flex', gap: '4px', alignItems: 'center' }}>
                                <span style={{ width: '8px', height: '8px', background: '#d946ef', borderRadius: '50%', display: 'inline-block', animation: 'pulse 1s infinite' }}></span>
                                <span style={{ width: '8px', height: '8px', background: '#d946ef', borderRadius: '50%', display: 'inline-block', animation: 'pulse 1s infinite 0.2s' }}></span>
                                <span style={{ width: '8px', height: '8px', background: '#d946ef', borderRadius: '50%', display: 'inline-block', animation: 'pulse 1s infinite 0.4s' }}></span>
                            </div>
                        </div>
                    )
                )}
                <div ref={messagesEndRef} />
            </div>

            <div style={promptWrapperStyle}>
                {/* Deep Research mode indicator banner */}
                {isDeepResearch && !loading && (
                    <div style={{
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        gap: '8px',
                        marginBottom: '8px',
                        padding: '7px 14px',
                        backgroundColor: 'rgba(245,158,11,0.08)',
                        border: '1px solid rgba(245,158,11,0.2)',
                        borderRadius: '12px',
                        animation: 'fadeIn 0.3s ease-out',
                    }}>
                        <span style={{ fontSize: '0.9rem' }}>🔬</span>
                        <span style={{ color: '#f59e0b', fontSize: '0.82rem', fontWeight: '600' }}>
                            Deep Research Mode — Your query will be analyzed across multiple sub-topics and synthesized into a comprehensive report
                        </span>
                        {deepResearchQuota && !deepResearchQuota.is_unlimited && (
                            <span style={{
                                marginLeft: '8px',
                                padding: '2px 8px',
                                backgroundColor: deepResearchQuota.queries_remaining === 0 ? 'rgba(239,68,68,0.15)' : 'rgba(245,158,11,0.15)',
                                border: `1px solid ${deepResearchQuota.queries_remaining === 0 ? 'rgba(239,68,68,0.3)' : 'rgba(245,158,11,0.3)'}`,
                                borderRadius: '20px',
                                color: deepResearchQuota.queries_remaining === 0 ? '#ef4444' : '#f59e0b',
                                fontSize: '0.75rem',
                                fontWeight: '700',
                                whiteSpace: 'nowrap',
                            }}>
                                {deepResearchQuota.queries_remaining}/{deepResearchQuota.daily_limit} left today
                            </span>
                        )}
                        {deepResearchQuota?.is_unlimited && (
                            <span style={{
                                marginLeft: '8px', padding: '2px 8px',
                                backgroundColor: 'rgba(52,211,153,0.1)',
                                border: '1px solid rgba(52,211,153,0.25)',
                                borderRadius: '20px', color: '#34d399',
                                fontSize: '0.75rem', fontWeight: '700',
                            }}>∞ Unlimited</span>
                        )}
                    </div>
                )}
                {/* Typeahead suggestions — above toolbar, outside PromptToolbar to avoid transform clipping */}
                {showSuggestions && suggestions.length > 0 && (
                    <div style={{ position: 'relative', marginBottom: '6px' }}>
                        <SuggestionDropdown
                            suggestions={suggestions}
                            onSelect={handleSuggestionSelect}
                            onClose={() => { setShowSuggestions(false); setSuggestions([]); }}
                        />
                    </div>
                )}

                {/* No-results hint in search mode */}
                {chatMode === 'search' && !showSuggestions && inputValue.trim().length >= 2 && (
                    <div style={{
                        display: 'flex',
                        alignItems: 'center',
                        gap: '8px',
                        marginBottom: '6px',
                        padding: '8px 16px',
                        backgroundColor: 'rgba(217,70,239,0.06)',
                        border: '1px solid rgba(217,70,239,0.15)',
                        borderRadius: '12px',
                        animation: 'fadeIn 0.2s ease-out',
                    }}>
                        <FiSearch size={13} style={{ color: '#d946ef', flexShrink: 0 }} />
                        <span style={{ color: '#94a3b8', fontSize: '0.82rem' }}>
                            No matching history found for this query.
                        </span>
                    </div>
                )}

                <PromptToolbar
                    inputValue={inputValue}
                    setInputValue={setInputValue}
                    handleSend={handleSend}
                    isListening={isListening}
                    toggleListening={toggleListening}
                    uploadedFiles={uploadedFiles}
                    setUploadedFiles={setUploadedFiles}
                    loading={loading}
                    handleStop={handleStop}
                    isDeepResearch={isDeepResearch}
                    setIsDeepResearch={setIsDeepResearch}
                    deepResearchQuota={deepResearchQuota}
                    onSearchSubmit={handleSearchSubmit}
                    textareaRef={textareaRef}
                    chatMode={chatMode}
                />

                {/* ── Mode Toggle — bottom center ─────────────────────────────── */}
                <div style={{
                    display: 'flex',
                    justifyContent: 'center',
                    marginTop: '10px',
                    paddingBottom: '2px',
                }}>
                    <div
                        id="mode-toggle"
                        role="group"
                        aria-label="Chat mode toggle"
                        style={{
                            display: 'inline-flex',
                            position: 'relative',
                            background: 'rgba(255,255,255,0.04)',
                            border: '1px solid rgba(255,255,255,0.1)',
                            borderRadius: '30px',
                            padding: '3px',
                            gap: '0',
                            backdropFilter: 'blur(8px)',
                            boxShadow: '0 4px 20px rgba(0,0,0,0.25)',
                        }}
                    >
                        {/* Sliding pill indicator */}
                        <div style={{
                            position: 'absolute',
                            top: '3px',
                            left: chatMode === 'ai' ? '3px' : 'calc(50% + 1px)',
                            width: 'calc(50% - 4px)',
                            height: 'calc(100% - 6px)',
                            borderRadius: '24px',
                            background: chatMode === 'ai'
                                ? 'linear-gradient(135deg, rgba(139,92,246,0.4), rgba(217,70,239,0.3))'
                                : 'linear-gradient(135deg, rgba(217,70,239,0.4), rgba(139,92,246,0.3))',
                            border: chatMode === 'ai'
                                ? '1px solid rgba(139,92,246,0.4)'
                                : '1px solid rgba(217,70,239,0.4)',
                            boxShadow: chatMode === 'ai'
                                ? '0 0 12px rgba(139,92,246,0.25)'
                                : '0 0 12px rgba(217,70,239,0.25)',
                            transition: 'left 0.28s cubic-bezier(0.4,0,0.2,1), background 0.28s, border 0.28s, box-shadow 0.28s',
                            pointerEvents: 'none',
                        }} />

                        {/* AI button */}
                        <button
                            id="mode-toggle-ai"
                            onClick={() => handleSetChatMode('ai')}
                            style={{
                                position: 'relative',
                                display: 'flex',
                                alignItems: 'center',
                                gap: '6px',
                                padding: '6px 18px',
                                borderRadius: '24px',
                                border: 'none',
                                background: 'transparent',
                                color: chatMode === 'ai' ? '#e2e8f0' : '#475569',
                                fontSize: '0.82rem',
                                fontWeight: chatMode === 'ai' ? '600' : '500',
                                cursor: 'pointer',
                                transition: 'color 0.25s',
                                letterSpacing: '0.3px',
                                whiteSpace: 'nowrap',
                                zIndex: 1,
                            }}
                        >
                            <span style={{ fontSize: '0.9rem' }}>🤖</span>
                            AI Mode
                        </button>

                        {/* Search button */}
                        <button
                            id="mode-toggle-search"
                            onClick={() => handleSetChatMode('search')}
                            style={{
                                position: 'relative',
                                display: 'flex',
                                alignItems: 'center',
                                gap: '6px',
                                padding: '6px 18px',
                                borderRadius: '24px',
                                border: 'none',
                                background: 'transparent',
                                color: chatMode === 'search' ? '#e2e8f0' : '#475569',
                                fontSize: '0.82rem',
                                fontWeight: chatMode === 'search' ? '600' : '500',
                                cursor: 'pointer',
                                transition: 'color 0.25s',
                                letterSpacing: '0.3px',
                                whiteSpace: 'nowrap',
                                zIndex: 1,
                            }}
                        >
                            <FiSearch size={13} />
                            Search
                        </button>
                    </div>
                </div>
                {/* ──────────────────────────────────────────────────────────── */}

            </div>

        </div>
    );
};

export default ChatMockup;