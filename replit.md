# HireReady — AI-Powered Resume Optimization Platform

## Project Overview
HireReady is a premium, enterprise-grade SaaS frontend UI for an AI-powered resume optimization platform. The frontend is built entirely with HTML, CSS, and vanilla JavaScript — no frameworks, no dependencies.

## Architecture

### File Structure
```
hireready/
├── index.html           — Landing page
├── dashboard.html       — Main product dashboard
├── resume-builder.html  — Resume editor with live preview
├── interview-coach.html — ChatGPT-style interview practice
├── resume-history.html  — Resume version management
├── settings.html        — User preferences and account
├── styles.css           — Global design system (CSS variables, components)
├── script.js            — UI interactions (theme, chat, animations, etc.)
└── public/              — Static assets

server.py               — Python HTTP server (serves hireready/ on port 5000)
```

### Stack
- **Frontend**: Pure HTML5, CSS3, Vanilla JavaScript (ES6+)
- **Server**: Python `http.server` (simple static file server)
- **Port**: 5000 (webview)
- **Fonts**: Inter via Google Fonts
- **Icons**: Inline SVG

## Design System
The design is defined via CSS custom properties in `styles.css`:
- Light and dark themes via `[data-theme="dark"]` on `<html>`
- Theme persisted in `localStorage` via `hr-theme` key
- CSS variables cover: colors, spacing, shadows, radii, transitions
- Inspired by: Stripe, Linear, Vercel

## Key Features
- **Landing page** with hero, features grid, how-it-works, and CTA
- **Dashboard** with ATS score ring (SVG), skill radar (SVG), category progress bars, skill gap tags, expandable AI insights panel
- **Resume Builder** with split-pane editor/live preview and template selector
- **Interview Coach** with full chat UI, typing indicator, suggested prompts, keyboard shortcuts
- **Resume History** with sortable table, ATS score bars, download/edit/delete actions
- **Settings** with profile form, toggle switches, plan usage

## Development Notes
- Compatible with a future Python Flask backend (all pages use `<form>` elements and data attributes)
- All JavaScript is in `script.js`, initialized on `DOMContentLoaded`
- Mobile responsive with collapsible sidebar overlay
- No build step required — edit and refresh
