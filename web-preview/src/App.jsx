import React, { useEffect, useState } from 'react';
// For syncing markdown content
import { Button } from '@mui/material';
import ReactMarkdown from 'react-markdown';
import { motion } from 'framer-motion';
import Container from '@mui/material/Container';
import CssBaseline from '@mui/material/CssBaseline';
import Box from '@mui/material/Box';
import Typography from '@mui/material/Typography';
import Switch from '@mui/material/Switch';
import Paper from '@mui/material/Paper';

// Custom styles for markdown elements
const markdownSx = (darkMode) => ({
  '& h1': {
    fontSize: '2.7rem',
    fontWeight: 800,
    margin: '2.2rem 0 1.2rem 0',
    color: darkMode ? '#A9D2FF' : '#2451A6',
    borderLeft: `7px solid ${darkMode ? '#E0B3FF' : '#6C3EC1'}`,
    borderBottom: `2px solid ${darkMode ? '#38404A' : '#DCE6F6'}`,
    padding: '0.2rem 0.7rem 0.3rem 1.2rem',
    background: darkMode
      ? 'linear-gradient(90deg, #202B38 80%, rgba(233,179,255,0.09) 100%)'
      : 'linear-gradient(90deg, #F6F8FA 80%, rgba(108,62,193,0.07) 100%)',
    borderRadius: '0 14px 14px 0',
    boxShadow: darkMode ? '0 2px 10px #151a24' : '0 2px 10px #e6e6f7',
    transition: 'color 0.2s, box-shadow 0.2s',
    cursor: 'pointer',
    '&:hover': {
      color: darkMode ? '#E0B3FF' : '#6C3EC1',
      boxShadow: darkMode ? '0 4px 16px #23293d' : '0 4px 16px #d0cfff',
      textDecoration: 'underline',
    },
  },
  '& h2': {
    fontSize: '2.1rem',
    fontWeight: 700,
    margin: '1.9rem 0 1.1rem 0',
    color: darkMode ? '#E0B3FF' : '#6C3EC1',
    borderLeft: `5px solid ${darkMode ? '#A9D2FF' : '#2451A6'}`,
    borderBottom: `1.5px solid ${darkMode ? '#38404A' : '#E7D8FB'}`,
    padding: '0.18rem 0.6rem 0.22rem 0.9rem',
    background: darkMode
      ? 'linear-gradient(90deg, #23293d 85%, rgba(169,210,255,0.08) 100%)'
      : 'linear-gradient(90deg, #F4F9FF 85%, rgba(36,81,166,0.06) 100%)',
    borderRadius: '0 10px 10px 0',
    boxShadow: darkMode ? '0 1px 6px #1a2233' : '0 1px 6px #e7d8fb',
    transition: 'color 0.2s, box-shadow 0.2s',
    cursor: 'pointer',
    '&:hover': {
      color: darkMode ? '#A9D2FF' : '#2451A6',
      boxShadow: darkMode ? '0 2px 12px #23293d' : '0 2px 12px #e7d8fb',
      textDecoration: 'underline',
    },
  },
  '& h3': {
    fontSize: '1.5rem',
    fontWeight: 600,
    margin: '1.7rem 0 1.1rem 0',
    color: darkMode ? '#7FE7DC' : '#2B7A78',
    borderLeft: `3.5px solid ${darkMode ? '#7FE7DC' : '#2B7A78'}`,
    padding: '0.12rem 0.5rem 0.12rem 0.7rem',
    background: darkMode ? '#202B38' : '#F7F9FB',
    borderRadius: '0 7px 7px 0',
    cursor: 'pointer',
    transition: 'color 0.2s',
    '&:hover': {
      color: darkMode ? '#A9D2FF' : '#2451A6',
      textDecoration: 'underline',
    },
  },
  '& h4, & h5, & h6': {
    fontWeight: 500,
    margin: '1.2rem 0 0.7rem 0',
    color: darkMode ? '#C9D1D9' : '#5A5A5A',
    borderLeft: `2.5px solid ${darkMode ? '#C9D1D9' : '#5A5A5A'}`,
    padding: '0.09rem 0.3rem 0.09rem 0.5rem',
    background: darkMode ? '#23293d' : '#F7F9FB',
    borderRadius: '0 5px 5px 0',
    cursor: 'pointer',
    transition: 'color 0.2s',
    '&:hover': {
      color: darkMode ? '#E0B3FF' : '#6C3EC1',
      textDecoration: 'underline',
    },
  },
  '& p': {
    lineHeight: 1.8,
    fontSize: '1.13rem',
    margin: '0.7rem 0',
    color: darkMode ? '#E3E8EE' : '#232323',
  },
  '& ul, & ol': {
    margin: '1.1rem 0 1.1rem 2.2rem',
    fontSize: '1.12rem',
    paddingLeft: '1.7rem',
    lineHeight: 1.9,
    position: 'relative',
  },
  '& ul': {
    listStyle: 'none',
    paddingLeft: '1.7rem',
  },
  '& ul li': {
    position: 'relative',
    margin: '0.45rem 0',
    paddingLeft: '1.2rem',
  },
  '& ul li::before': {
    content: '"•"',
    position: 'absolute',
    left: 0,
    color: darkMode ? '#7FE7DC' : '#2B7A78',
    fontWeight: 700,
    fontSize: '1.15em',
    lineHeight: 1,
    top: '0.15em',
    transition: 'color 0.2s',
  },
  '& ol': {
    listStyle: 'decimal',
    paddingLeft: '1.7rem',
  },
  '& ol li': {
    margin: '0.45rem 0',
    paddingLeft: '0.4rem',
  },
  '& li': {
    margin: '0.45rem 0',
    transition: 'background 0.2s',
    borderRadius: '4px',
    cursor: 'default',
  },
  '& li:hover': {
    background: darkMode ? '#23293d' : '#F4F9FF',
  },
  '& a': {
    color: darkMode ? '#7FD6FF' : '#1976d2',
    textDecoration: 'none',
    fontWeight: 500,
    letterSpacing: '0.01em',
    borderBottom: `2px solid ${darkMode ? '#7FD6FF44' : '#1976d244'}`,
    padding: '0.1em 0.2em',
    borderRadius: '5px',
    transition: 'color 0.2s, background 0.2s, border-bottom 0.25s',
    boxShadow: 'none',
    position: 'relative',
    '&:hover': {
      color: darkMode ? '#A9D2FF' : '#0d47a1',
      background: darkMode ? '#22334C' : '#F0F7FF',
      borderBottom: `2.5px solid ${darkMode ? '#A9D2FF' : '#0d47a1'}`,
      boxShadow: darkMode ? '0 2px 8px #22334C66' : '0 2px 8px #F0F7FF66',
      textDecoration: 'none',
    },
    '&::after': {
      content: '""',
      display: 'inline-block',
      marginLeft: '0.2em',
      transition: 'opacity 0.2s',
    },
  },
  '& blockquote': {
    borderLeft: `4px solid ${darkMode ? '#7FD6FF' : '#1976d2'}`,
    background: darkMode ? '#202B38' : '#F4F9FF',
    color: darkMode ? '#B0BEC5' : '#37474f',
    fontStyle: 'italic',
    margin: '1.5rem 0',
    padding: '1rem 1.5rem',
    borderRadius: '8px',
  },
  '& pre': {
    background: darkMode ? '#23293d' : '#F7F9FB',
    color: darkMode ? '#E3E8EE' : '#222',
    borderRadius: '8px',
    padding: '1rem',
    overflowX: 'auto',
    margin: '1.2rem 0',
    fontSize: '1.05rem',
    boxShadow: darkMode ? '0 2px 8px #111' : '0 2px 8px #E3E8EE',
  },
  '& code': {
    background: darkMode ? '#263040' : '#E6EDF7',
    color: darkMode ? '#E3E8EE' : '#222',
    borderRadius: '4px',
    padding: '0.2em 0.5em',
    fontFamily: 'Fira Mono, monospace',
    fontSize: '1em',
  },
  '& table': {
    width: '100%',
    borderCollapse: 'separate',
    borderSpacing: 0,
    margin: '1.5rem 0',
    fontSize: '1.09rem',
    background: darkMode ? '#202B38' : '#F7F9FB',
    borderRadius: '10px',
    overflow: 'hidden',
    boxShadow: darkMode ? '0 2px 12px #151a24' : '0 2px 12px #e6e6f7',
  },
  '& th, & td': {
    border: `1px solid ${darkMode ? '#38404A' : '#E3E8EE'}`,
    padding: '0.85rem 1.2rem',
    textAlign: 'left',
    transition: 'background 0.2s',
  },
  '& th': {
    background: darkMode ? 'linear-gradient(90deg, #283347 80%, #202B38 100%)' : 'linear-gradient(90deg, #E3F2FD 80%, #F7F9FB 100%)',
    fontWeight: 700,
    color: darkMode ? '#A9D2FF' : '#2451A6',
    borderBottom: `2.5px solid ${darkMode ? '#A9D2FF' : '#2451A6'}`,
    letterSpacing: '0.03em',
  },
  '& tr': {
    transition: 'background 0.18s',
  },
  '& tr:hover td': {
    background: darkMode ? '#23293d' : '#F4F9FF',
  },
  '& img': {
    maxWidth: '100%',
    borderRadius: '8px',
    margin: '1rem 0',
    boxShadow: darkMode ? '0 2px 8px #111' : '0 2px 8px #B2B8C2',
  },
});

const fetchMarkdown = async () => {
  const response = await fetch('/content.md');
  return await response.text();
};

const FONT_OPTIONS = [
  { label: 'Merriweather', value: 'Merriweather, serif', import: 'Merriweather:wght@400;700' },
  { label: 'Georgia', value: 'Georgia, serif', import: null },
  { label: 'Lora', value: 'Lora, serif', import: 'Lora:wght@400;700' },
  { label: 'PT Serif', value: 'PT Serif, serif', import: 'PT+Serif:wght@400;700' },
  { label: 'Inter', value: 'Inter, sans-serif', import: 'Inter:wght@400;700' },
  { label: 'Roboto', value: 'Roboto, sans-serif', import: 'Roboto:wght@400;700' },
  { label: 'Open Sans', value: 'Open Sans, sans-serif', import: 'Open+Sans:wght@400;700' },
  { label: 'Source Sans Pro', value: 'Source Sans Pro, sans-serif', import: 'Source+Sans+Pro:wght@400;700' },
  { label: 'Noto Sans', value: 'Noto Sans, sans-serif', import: 'Noto+Sans:wght@400;700' },
  { label: 'Segoe UI', value: 'Segoe UI, sans-serif', import: null },
  { label: 'Nunito', value: 'Nunito, sans-serif', import: 'Nunito:wght@400;700' },
  { label: 'Quicksand', value: 'Quicksand, sans-serif', import: 'Quicksand:wght@400;700' },
];

function loadGoogleFont(fontImport) {
  if (!fontImport) return;
  const id = `google-font-${fontImport.replace(/[^a-zA-Z0-9]/g, '')}`;
  if (document.getElementById(id)) return;
  const link = document.createElement('link');
  link.id = id;
  link.rel = 'stylesheet';
  link.href = `https://fonts.googleapis.com/css2?family=${fontImport}&display=swap`;
  document.head.appendChild(link);
}

export default function App() {
  const [markdown, setMarkdown] = useState('');
  const [darkMode, setDarkMode] = useState(false);
  const [font, setFont] = useState(FONT_OPTIONS[0].value);

  // Load default font (Google Fonts)
  useEffect(() => {
    const selected = FONT_OPTIONS.find(f => f.value === font);
    if (selected && selected.import) loadGoogleFont(selected.import);
  }, [font]);

  // Sync content.md from root to public on mount
  useEffect(() => {
    fetchMarkdown().then(setMarkdown);
  }, []);

  // Manual sync handler
  const handleSyncContent = async () => {
    // Call backend endpoint to sync content (to be implemented)
    await fetch('/sync-content', { method: 'POST' });
    fetchMarkdown().then(setMarkdown);
  };

  return (
    <Box sx={{ bgcolor: darkMode ? '#121212' : '#fafafa', minHeight: '100vh', transition: 'background 0.5s' }}>
      <CssBaseline />
      <Container maxWidth="md" sx={{ pt: 4 }}>
        <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
          <Typography variant="h4" fontWeight="bold">Markdown Preview</Typography>
          <Box display="flex" alignItems="center" gap={2}>
            <Button onClick={handleSyncContent} variant="outlined" size="small" sx={{mr:2}}>
              Sync Content
            </Button>
            <Box display="flex" alignItems="center">
              <Typography sx={{mr:1}}>Font</Typography>
              <select
                value={font}
                onChange={e => setFont(e.target.value)}
                style={{
                  fontSize: '1rem',
                  padding: '0.25rem 0.5rem',
                  borderRadius: 6,
                  border: '1px solid #ccc',
                  background: darkMode ? '#23293d' : '#fff',
                  color: darkMode ? '#fff' : '#222',
                  fontFamily: font,
                }}
              >
                {FONT_OPTIONS.map(opt => (
                  <option value={opt.value} key={opt.label} style={{fontFamily: opt.value}}>{opt.label}</option>
                ))}
              </select>
            </Box>
            <Typography>Dark Mode</Typography>
            <Switch checked={darkMode} onChange={() => setDarkMode(!darkMode)} />
          </Box>
        </Box>
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
        >
          <Paper elevation={3} sx={{ p: 3, bgcolor: darkMode ? '#18202A' : '#F6F8FA', color: darkMode ? '#E3E8EE' : '#232323', transition: 'background 0.5s, color 0.5s' }}>
            <Box sx={{...markdownSx(darkMode), fontFamily: font}}>
              <ReactMarkdown
                components={{
                  h1: ({node, ...props}) => (
                    <motion.h1 initial={{opacity: 0, y: -30}} whileInView={{opacity: 1, y: 0}} viewport={{once: true, amount: 0.6}} transition={{duration: 0.5}} {...props} />
                  ),
                  h2: ({node, ...props}) => (
                    <motion.h2 initial={{opacity: 0, y: -20}} whileInView={{opacity: 1, y: 0}} viewport={{once: true, amount: 0.6}} transition={{duration: 0.5, delay: 0.1}} {...props} />
                  ),
                  h3: ({node, ...props}) => (
                    <motion.h3 initial={{opacity: 0, y: -10}} whileInView={{opacity: 1, y: 0}} viewport={{once: true, amount: 0.6}} transition={{duration: 0.5, delay: 0.15}} {...props} />
                  ),
                  blockquote: ({node, ...props}) => (
                    <motion.blockquote initial={{x: -60, opacity: 0}} whileInView={{x: 0, opacity: 1}} viewport={{once: true, amount: 0.5}} transition={{duration: 0.7, type: 'spring'}} {...props} />
                  ),
                  img: ({node, ...props}) => {
                    // Video thumbnail detection (YouTube/Vimeo)
                    const url = props.src || '';
                    const ytMatch = url.match(/(?:youtube\.com\/(?:[^\/]+\/.+\/|(?:v|e(?:mbed)?)\/|.*[?&]v=)|youtu\.be\/)([\w-]{11})/);
                    const vimeoMatch = url.match(/vimeo\.com\/(\d+)/);
                    if (ytMatch) {
                      const vid = ytMatch[1];
                      const thumb = `https://img.youtube.com/vi/${vid}/hqdefault.jpg`;
                      return (
                        <motion.a href={url} target="_blank" rel="noopener noreferrer" style={{display:'inline-block',borderRadius:12,boxShadow:'0 4px 18px #0002',overflow:'hidden',position:'relative',margin:'1rem 0',verticalAlign:'middle'}} initial={{scale:0.85,opacity:0}} whileInView={{scale:1,opacity:1}} viewport={{once:true,amount:0.5}} transition={{duration:0.5}}>
                          <img src={thumb} alt="YouTube video thumbnail" style={{width:'340px',maxWidth:'100%',borderRadius:12,display:'block',filter:'brightness(0.92)'}} onError={e=>e.target.style.display='none'} />
                          <span style={{position:'absolute',top:'50%',left:'50%',transform:'translate(-50%,-50%)',background:'rgba(0,0,0,0.55)',borderRadius:'50%',padding:18}}>
                            <svg width="32" height="32" viewBox="0 0 32 32"><circle cx="16" cy="16" r="16" fill="#fff8"/><polygon points="13,10 24,16 13,22" fill="#2451A6"/></svg>
                          </span>
                        </motion.a>
                      );
                    }
                    if (vimeoMatch) {
                      const vid = vimeoMatch[1];
                      const thumb = `https://vumbnail.com/${vid}.jpg`;
                      return (
                        <motion.a href={url} target="_blank" rel="noopener noreferrer" style={{display:'inline-block',borderRadius:12,boxShadow:'0 4px 18px #0002',overflow:'hidden',position:'relative',margin:'1rem 0',verticalAlign:'middle'}} initial={{scale:0.85,opacity:0}} whileInView={{scale:1,opacity:1}} viewport={{once:true,amount:0.5}} transition={{duration:0.5}}>
                          <img src={thumb} alt="Vimeo video thumbnail" style={{width:'340px',maxWidth:'100%',borderRadius:12,display:'block',filter:'brightness(0.92)'}} onError={e=>e.target.style.display='none'} />
                          <span style={{position:'absolute',top:'50%',left:'50%',transform:'translate(-50%,-50%)',background:'rgba(0,0,0,0.55)',borderRadius:'50%',padding:18}}>
                            <svg width="32" height="32" viewBox="0 0 32 32"><circle cx="16" cy="16" r="16" fill="#fff8"/><polygon points="13,10 24,16 13,22" fill="#2451A6"/></svg>
                          </span>
                        </motion.a>
                      );
                    }
                    // Fallback for normal images
                    return (
                      <motion.img initial={{scale: 0.7, opacity: 0}} whileInView={{scale: 1, opacity: 1}} viewport={{once: true, amount: 0.5}} transition={{duration: 0.5}} style={{display: 'block', margin: '1rem auto', maxWidth:'100%', borderRadius:8, boxShadow:'0 2px 8px #0001'}} onError={e=>e.target.style.opacity=0.3} {...props} />
                    );
                  },
                  ul: ({node, ...props}) => (
                    <motion.ul initial="hidden" whileInView="visible" viewport={{once: true, amount: 0.4}} variants={{hidden: {}, visible: {transition: {staggerChildren: 0.08}}}} {...props} />
                  ),
                  ol: ({node, ...props}) => (
                    <motion.ol initial="hidden" whileInView="visible" viewport={{once: true, amount: 0.4}} variants={{hidden: {}, visible: {transition: {staggerChildren: 0.08}}}} {...props} />
                  ),
                  li: ({node, ...props}) => (
                    <motion.li initial={{opacity: 0, x: -20}} whileInView={{opacity: 1, x: 0}} viewport={{once: true, amount: 0.5}} transition={{duration: 0.35}} {...props} />
                  ),
                  table: ({node, ...props}) => (
                    <motion.table initial={{opacity: 0}} whileInView={{opacity: 1}} viewport={{once: true, amount: 0.5}} transition={{duration: 0.5}} {...props} />
                  )
                }}
              >
                {markdown}
              </ReactMarkdown>
            </Box>
          </Paper>
        </motion.div>
      </Container>
    </Box>
  );
}
