# Site-wide layout fixes: nothing hidden under the sticky header, nothing cut off
CSS = """
/* anchors & scroll targets land below the sticky header (height set by JS in --hdr) */
html{scroll-padding-top:calc(var(--hdr,96px) + 14px)!important}
*{scroll-margin-top:0!important}
/* long email links wrap instead of running off the screen */
a[href^="mailto:"]{overflow-wrap:anywhere;word-break:break-word}
/* app: page intro text is not covered by the cards that float up over the hero */
html.is-app .hero .wrap.fhwrap.cpt{padding-bottom:86px!important}
/* header name never runs under the account button */
header.site .brand{min-width:0}header.site .brand>span{min-width:0;overflow:hidden}
header.site .brand b{display:block;white-space:nowrap}
/* price box on passport/visa cards stays inside its card */
.vrates{min-width:min(280px,100%)!important;max-width:100%;box-sizing:border-box}.vhead>*{min-width:0;max-width:100%}
/* tracking field shows its full hint */
#trk_ref{width:100%;max-width:340px;box-sizing:border-box;text-transform:none}
"""
JS = """<script>(function(){var d=document.documentElement,h=document.querySelector('header.site');
function hdr(){if(h)d.style.setProperty('--hdr',Math.round(h.getBoundingClientRect().height)+'px');}
function fit(){var b=document.querySelector('header.site .brand b');if(!b)return;b.style.removeProperty('font-size');
 var a=b.closest('.brand'),nx=a&&a.nextElementSibling;while(nx&&!(nx.getBoundingClientRect().width>0))nx=nx.nextElementSibling;
 var fs=parseFloat(getComputedStyle(b).fontSize),n=0;
 function bad(){var r=b.getBoundingClientRect(),over=b.scrollWidth>b.clientWidth+1;if(nx){var l=nx.getBoundingClientRect().left;over=over||(b.getBoundingClientRect().left+b.scrollWidth>l-16);}return over;}
 while(bad()&&fs>11&&n++<40){fs-=.5;b.style.setProperty('font-size',fs+'px','important');}}
/* a hidden page banner must not leave the next block pulled up under the header */
function lift(){document.querySelectorAll('section.hero').forEach(function(x){var n=x.nextElementSibling;if(!n)return;
 if(getComputedStyle(x).display==='none'){if(parseFloat(getComputedStyle(n).marginTop)<0){n.style.setProperty('margin-top','0px','important');n.dataset.lift=1;}}
 else if(n.dataset.lift){n.style.removeProperty('margin-top');delete n.dataset.lift;}});}
function all(){lift();hdr();fit();}all();addEventListener('load',all);addEventListener('resize',all);if(document.fonts&&document.fonts.ready)document.fonts.ready.then(all);
if(window.ResizeObserver&&h)new ResizeObserver(hdr).observe(h);
/* when a page opens at #section, re-align it once the header size is known */
if(location.hash){addEventListener('load',function(){try{var t=document.getElementById(decodeURIComponent(location.hash.slice(1)));if(t)setTimeout(function(){t.scrollIntoView({block:'start'});},60);}catch(_){}});}
})();</script>"""
