import React, { useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { vscDarkPlus } from 'react-syntax-highlighter/dist/esm/styles/prism';
import { FiChevronDown, FiChevronUp, FiCopy, FiCheck, FiDownload, FiClock, FiZap, FiBook, FiSearch, FiFeather } from 'react-icons/fi';

// ── Code block with copy button ────────────────────────────────────────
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
                customStyle={{ borderRadius: '8px', margin: 0, paddingTop: '2.2rem', fontSize: '0.85rem' }}
            >
                {codeText}
            </SyntaxHighlighter>
        </div>
    );
};

// ── Section icons mapping ──────────────────────────────────────────────────
const SECTION_ICONS = {
    'Executive Summary': '📋',
    'Introduction': '📖',
    'Key Findings': '🔍',
    'Analysis & Insights': '🧠',
    'Conclusion': '🎯',
};

const SECTION_COLORS = {
    'Executive Summary': '#06b6d4',
    'Introduction': '#8b5cf6',
    'Key Findings': '#f59e0b',
    'Analysis & Insights': '#d946ef',
    'Conclusion': '#34d399',
};

// ── Markdown renderer (shared) ────────────────────────────────────────────
const MarkdownContent = ({ content }) => (
    <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        components={{
            code({ inline, className, children, ...props }) {
                const match = /language-(\w+)/.exec(className || '');
                return !inline && match ? (
                    <CodeBlock language={match[1]}>{children}</CodeBlock>
                ) : (
                    <code className={className} style={{ backgroundColor: 'rgba(255,255,255,0.1)', padding: '2px 6px', borderRadius: '4px', fontSize: '0.9em' }} {...props}>
                        {children}
                    </code>
                );
            },
            h1: ({ children }) => <h1 style={{ color: '#f8fafc', fontSize: '1.4rem', fontWeight: '700', margin: '1rem 0 0.5rem', borderBottom: '1px solid rgba(255,255,255,0.1)', paddingBottom: '0.4rem' }}>{children}</h1>,
            h2: ({ children }) => <h2 style={{ color: '#e2e8f0', fontSize: '1.2rem', fontWeight: '700', margin: '1rem 0 0.5rem' }}>{children}</h2>,
            h3: ({ children }) => <h3 style={{ color: '#cbd5e1', fontSize: '1.05rem', fontWeight: '600', margin: '0.8rem 0 0.4rem' }}>{children}</h3>,
            p: ({ children }) => <p style={{ color: '#cbd5e1', lineHeight: '1.7', margin: '0.5rem 0' }}>{children}</p>,
            ul: ({ children }) => <ul style={{ paddingLeft: '1.4rem', margin: '0.5rem 0', color: '#cbd5e1' }}>{children}</ul>,
            ol: ({ children }) => <ol style={{ paddingLeft: '1.4rem', margin: '0.5rem 0', color: '#cbd5e1' }}>{children}</ol>,
            li: ({ children }) => <li style={{ marginBottom: '0.3rem', lineHeight: '1.6' }}>{children}</li>,
            strong: ({ children }) => <strong style={{ color: '#f8fafc', fontWeight: '700' }}>{children}</strong>,
            blockquote: ({ children }) => <blockquote style={{ borderLeft: '3px solid #d946ef', paddingLeft: '1rem', margin: '0.8rem 0', color: '#94a3b8', fontStyle: 'italic' }}>{children}</blockquote>,
        }}
    >
        {content}
    </ReactMarkdown>
);

// ── Collapsible Section ───────────────────────────────────────────────────
const ResearchSection = ({ section, defaultOpen }) => {
    const [isOpen, setIsOpen] = useState(defaultOpen);
    const color = SECTION_COLORS[section.title] || '#d946ef';
    const icon = SECTION_ICONS[section.title] || '📄';

    return (
        <div style={{
            border: `1px solid rgba(255,255,255,0.08)`,
            borderLeft: `3px solid ${color}`,
            borderRadius: '12px',
            overflow: 'hidden',
            marginBottom: '12px',
            backgroundColor: 'rgba(15, 23, 42, 0.5)',
            transition: 'box-shadow 0.2s',
        }}
            onMouseEnter={e => e.currentTarget.style.boxShadow = `0 0 20px ${color}20`}
            onMouseLeave={e => e.currentTarget.style.boxShadow = 'none'}
        >
            {/* Header */}
            <div
                onClick={() => setIsOpen(o => !o)}
                style={{
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'space-between',
                    padding: '14px 18px',
                    cursor: 'pointer',
                    userSelect: 'none',
                    backgroundColor: isOpen ? 'rgba(255,255,255,0.03)' : 'transparent',
                }}
            >
                <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                    <span style={{ fontSize: '1.1rem' }}>{icon}</span>
                    <span style={{ color, fontWeight: '700', fontSize: '0.95rem', letterSpacing: '0.3px' }}>
                        {section.title}
                    </span>
                </div>
                <div style={{ color: '#64748b', transition: 'transform 0.2s', transform: isOpen ? 'rotate(0deg)' : 'rotate(-90deg)' }}>
                    {isOpen ? <FiChevronUp size={16} /> : <FiChevronDown size={16} />}
                </div>
            </div>

            {/* Content */}
            {isOpen && (
                <div style={{
                    padding: '4px 18px 18px 18px',
                    borderTop: '1px solid rgba(255,255,255,0.06)',
                    animation: 'fadeIn 0.2s ease-out',
                }}>
                    <MarkdownContent content={section.content} />
                </div>
            )}
        </div>
    );
};

// ── Research Progress Indicator ───────────────────────────────────────────
export const DeepResearchProgress = ({ stage }) => {
    const stages = [
        { id: 'planning', label: 'Planning Research', icon: <FiBook size={14} />, desc: 'Decomposing your query into focused sub-questions...' },
        { id: 'researching', label: 'Researching', icon: <FiSearch size={14} />, desc: 'Investigating each sub-question in parallel...' },
        { id: 'synthesizing', label: 'Synthesizing', icon: <FiFeather size={14} />, desc: 'Compiling findings into a comprehensive report...' },
    ];

    const currentIdx = stages.findIndex(s => s.id === stage);

    return (
        <div style={{
            backgroundColor: 'rgba(15, 23, 42, 0.7)',
            backdropFilter: 'blur(12px)',
            border: '1px solid rgba(217, 70, 239, 0.3)',
            borderRadius: '16px',
            padding: '20px 24px',
            width: '100%',
            boxShadow: '0 0 30px rgba(217, 70, 239, 0.1)',
        }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '20px' }}>
                <div style={{
                    width: '10px', height: '10px', borderRadius: '50%',
                    backgroundColor: '#d946ef',
                    boxShadow: '0 0 8px #d946ef',
                    animation: 'pulse 1.2s ease-in-out infinite',
                }} />
                <span style={{ color: '#d946ef', fontWeight: '700', fontSize: '0.85rem', textTransform: 'uppercase', letterSpacing: '1px' }}>
                    Deep Research In Progress
                </span>
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
                {stages.map((s, idx) => {
                    const isDone = idx < currentIdx;
                    const isActive = idx === currentIdx;

                    return (
                        <div key={s.id} style={{ display: 'flex', alignItems: 'flex-start', gap: '12px' }}>
                            {/* Step indicator */}
                            <div style={{
                                width: '28px', height: '28px', borderRadius: '50%',
                                flexShrink: 0,
                                display: 'flex', alignItems: 'center', justifyContent: 'center',
                                backgroundColor: isDone ? '#34d399' : isActive ? '#d946ef' : 'rgba(255,255,255,0.05)',
                                border: isActive ? '2px solid #d946ef' : isDone ? '2px solid #34d399' : '2px solid rgba(255,255,255,0.1)',
                                boxShadow: isActive ? '0 0 12px rgba(217,70,239,0.5)' : isDone ? '0 0 8px rgba(52,211,153,0.3)' : 'none',
                                animation: isActive ? 'pulse 1.2s ease-in-out infinite' : 'none',
                                transition: 'all 0.3s',
                            }}>
                                {isDone
                                    ? <span style={{ color: '#0f172a', fontSize: '0.75rem', fontWeight: 'bold' }}>✓</span>
                                    : <span style={{ color: isActive ? '#fff' : '#475569' }}>{s.icon}</span>
                                }
                            </div>

                            <div style={{ flex: 1, paddingTop: '2px' }}>
                                <div style={{
                                    color: isDone ? '#34d399' : isActive ? '#f8fafc' : '#475569',
                                    fontWeight: isActive ? '600' : '500',
                                    fontSize: '0.9rem',
                                    transition: 'color 0.3s',
                                }}>
                                    {s.label}
                                </div>
                                {isActive && (
                                    <div style={{ color: '#94a3b8', fontSize: '0.8rem', marginTop: '3px', animation: 'fadeIn 0.3s' }}>
                                        {s.desc}
                                    </div>
                                )}
                            </div>
                        </div>
                    );
                })}
            </div>
        </div>
    );
};

// ── Main Deep Research Report Component ──────────────────────────────────
const DeepResearchReport = ({ data }) => {
    const [copied, setCopied] = useState(false);
    const [showSubQuestions, setShowSubQuestions] = useState(false);

    const handleCopyReport = () => {
        navigator.clipboard.writeText(`# Deep Research: ${data.query}\n\n${data.report}`);
        setCopied(true);
        setTimeout(() => setCopied(false), 2500);
    };

    const handleExport = () => {
        const blob = new Blob([`# Deep Research: ${data.query}\n\n${data.report}`], { type: 'text/markdown' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `deep-research-${data.query.slice(0, 40).replace(/\s+/g, '-').toLowerCase()}.md`;
        a.click();
        URL.revokeObjectURL(url);
    };

    // Fallback: if no sections parsed, show raw report
    const hasSections = data.sections && data.sections.length > 0;

    return (
        <div style={{
            width: '100%',
            backgroundColor: 'rgba(10, 17, 35, 0.6)',
            backdropFilter: 'blur(16px)',
            border: '1px solid rgba(217, 70, 239, 0.2)',
            borderRadius: '20px',
            overflow: 'hidden',
            boxShadow: '0 8px 40px rgba(217, 70, 239, 0.08)',
        }}>
            {/* ── Header ── */}
            <div style={{
                padding: '20px 24px',
                background: 'linear-gradient(135deg, rgba(217,70,239,0.12) 0%, rgba(59,130,246,0.08) 100%)',
                borderBottom: '1px solid rgba(255,255,255,0.07)',
            }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '12px' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                        <div style={{
                            padding: '8px',
                            background: 'linear-gradient(135deg, #d946ef, #3b82f6)',
                            borderRadius: '10px',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            boxShadow: '0 0 20px rgba(217,70,239,0.3)',
                        }}>
                            <span style={{ fontSize: '1.1rem' }}>🔬</span>
                        </div>
                        <div>
                            <div style={{ color: '#d946ef', fontSize: '0.75rem', fontWeight: '700', textTransform: 'uppercase', letterSpacing: '1px', marginBottom: '3px' }}>
                                Deep Research Report
                            </div>
                            <div style={{ color: '#f8fafc', fontWeight: '700', fontSize: '1.05rem', maxWidth: '500px', lineHeight: '1.3' }}>
                                {data.query}
                            </div>
                        </div>
                    </div>

                    {/* Action buttons */}
                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                        <button
                            onClick={handleCopyReport}
                            title="Copy full report as markdown"
                            style={{
                                display: 'flex', alignItems: 'center', gap: '6px',
                                padding: '7px 13px',
                                backgroundColor: 'rgba(255,255,255,0.06)',
                                border: '1px solid rgba(255,255,255,0.12)',
                                borderRadius: '10px',
                                color: copied ? '#34d399' : '#94a3b8',
                                fontSize: '0.8rem', cursor: 'pointer',
                                transition: 'all 0.2s',
                            }}
                            onMouseEnter={e => e.currentTarget.style.backgroundColor = 'rgba(255,255,255,0.1)'}
                            onMouseLeave={e => e.currentTarget.style.backgroundColor = 'rgba(255,255,255,0.06)'}
                        >
                            {copied ? <FiCheck size={13} /> : <FiCopy size={13} />}
                            {copied ? 'Copied!' : 'Copy'}
                        </button>
                        <button
                            onClick={handleExport}
                            title="Export as Markdown file"
                            style={{
                                display: 'flex', alignItems: 'center', gap: '6px',
                                padding: '7px 13px',
                                backgroundColor: 'rgba(217,70,239,0.1)',
                                border: '1px solid rgba(217,70,239,0.3)',
                                borderRadius: '10px',
                                color: '#d946ef',
                                fontSize: '0.8rem', cursor: 'pointer',
                                transition: 'all 0.2s',
                            }}
                            onMouseEnter={e => e.currentTarget.style.backgroundColor = 'rgba(217,70,239,0.18)'}
                            onMouseLeave={e => e.currentTarget.style.backgroundColor = 'rgba(217,70,239,0.1)'}
                        >
                            <FiDownload size={13} />
                            Export .md
                        </button>
                    </div>
                </div>

                {/* Metadata row */}
                <div style={{ display: 'flex', alignItems: 'center', gap: '18px', marginTop: '14px', flexWrap: 'wrap' }}>
                    {data.elapsed_seconds && (
                        <div style={{ display: 'flex', alignItems: 'center', gap: '5px', color: '#64748b', fontSize: '0.78rem' }}>
                            <FiClock size={12} />
                            {data.elapsed_seconds}s research time
                        </div>
                    )}
                    {data.sub_questions && (
                        <div style={{ display: 'flex', alignItems: 'center', gap: '5px', color: '#64748b', fontSize: '0.78rem' }}>
                            <FiSearch size={12} />
                            {data.sub_questions.length} sub-questions investigated
                        </div>
                    )}
                    {data.is_unlimited ? (
                        <div style={{ display: 'flex', alignItems: 'center', gap: '5px', color: '#34d399', fontSize: '0.78rem', fontWeight: '600' }}>
                            <FiZap size={12} />
                            Unlimited Access
                        </div>
                    ) : data.queries_remaining !== null && (
                        <div style={{
                            display: 'flex', alignItems: 'center', gap: '5px',
                            color: data.queries_remaining === 0 ? '#ef4444' : '#f59e0b',
                            fontSize: '0.78rem', fontWeight: '600'
                        }}>
                            <FiZap size={12} />
                            {data.queries_remaining === 0
                                ? 'Daily limit reached'
                                : `${data.queries_remaining} free ${data.queries_remaining === 1 ? 'query' : 'queries'} remaining today`
                            }
                        </div>
                    )}
                </div>

                {/* Sub-questions toggle */}
                {data.sub_questions && data.sub_questions.length > 0 && (
                    <div style={{ marginTop: '12px' }}>
                        <button
                            onClick={() => setShowSubQuestions(o => !o)}
                            style={{
                                display: 'flex', alignItems: 'center', gap: '6px',
                                background: 'none', border: 'none',
                                color: '#64748b', fontSize: '0.78rem', cursor: 'pointer',
                                padding: 0,
                            }}
                        >
                            {showSubQuestions ? <FiChevronUp size={12} /> : <FiChevronDown size={12} />}
                            {showSubQuestions ? 'Hide' : 'Show'} research sub-questions
                        </button>
                        {showSubQuestions && (
                            <div style={{
                                marginTop: '10px',
                                display: 'flex', flexDirection: 'column', gap: '6px',
                                animation: 'fadeIn 0.2s ease-out',
                            }}>
                                {data.sub_questions.map((sq, i) => (
                                    <div key={i} style={{
                                        display: 'flex', alignItems: 'flex-start', gap: '8px',
                                        padding: '8px 12px',
                                        backgroundColor: 'rgba(255,255,255,0.03)',
                                        borderRadius: '8px',
                                        border: '1px solid rgba(255,255,255,0.06)',
                                    }}>
                                        <span style={{ color: '#d946ef', fontSize: '0.75rem', fontWeight: '700', flexShrink: 0, marginTop: '2px' }}>
                                            Q{i + 1}
                                        </span>
                                        <span style={{ color: '#94a3b8', fontSize: '0.82rem', lineHeight: '1.5' }}>{sq}</span>
                                    </div>
                                ))}
                            </div>
                        )}
                    </div>
                )}
            </div>

            {/* ── Sections ── */}
            <div style={{ padding: '20px 24px' }}>
                {hasSections ? (
                    data.sections.map((section, i) => (
                        <ResearchSection
                            key={section.title}
                            section={section}
                            index={i}
                            defaultOpen={i === 0 || i === 1}
                        />
                    ))
                ) : (
                    // Fallback: raw markdown
                    <div style={{ color: '#cbd5e1' }}>
                        <MarkdownContent content={data.report} />
                    </div>
                )}
            </div>

            {/* ── Footer upgrade banner (for limited users who used their last query) ── */}
            {!data.is_unlimited && data.queries_remaining === 0 && (
                <div style={{
                    margin: '0 24px 20px',
                    padding: '14px 18px',
                    background: 'linear-gradient(135deg, rgba(217,70,239,0.12), rgba(59,130,246,0.08))',
                    border: '1px solid rgba(217,70,239,0.25)',
                    borderRadius: '12px',
                    display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '12px',
                    flexWrap: 'wrap',
                }}>
                    <div>
                        <div style={{ color: '#f8fafc', fontWeight: '600', fontSize: '0.9rem' }}>
                            You&apos;ve used your 1 free Deep Research query today
                        </div>
                        <div style={{ color: '#94a3b8', fontSize: '0.8rem', marginTop: '3px' }}>
                            Upgrade to Personal Pro, Education Pro, or Enterprise for unlimited access.
                        </div>
                    </div>
                    <a href="/pricing" style={{
                        padding: '8px 16px',
                        background: 'linear-gradient(135deg, #d946ef, #3b82f6)',
                        color: '#fff',
                        borderRadius: '10px',
                        fontSize: '0.85rem',
                        fontWeight: '700',
                        textDecoration: 'none',
                        whiteSpace: 'nowrap',
                        boxShadow: '0 4px 12px rgba(217,70,239,0.3)',
                    }}>
                        Upgrade Now →
                    </a>
                </div>
            )}
        </div>
    );
};

export default DeepResearchReport;
