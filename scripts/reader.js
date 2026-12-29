const byId = id => document.getElementById(id)
const get = key => {try{return localStorage.getItem('aae01-'+key)}catch{return null}}
const put = (key,value) => {try{localStorage.setItem('aae01-'+key,value)}catch{}}
const current=decodeURIComponent(location.pathname.split('/').pop()||'index.html')
for(const a of document.querySelectorAll('aside a')){
  if(a.getAttribute('href')===current){a.classList.add('active');a.setAttribute('aria-current','page')}
}
function setTheme(dark){
  document.documentElement.classList.toggle('dark',dark)
  byId('theme').textContent=dark?'浅色':'深色'
  put('theme',dark?'dark':'light')
}
setTheme(get('theme')==='dark')
byId('theme').onclick=()=>setTheme(!document.documentElement.classList.contains('dark'))
const side=byId('side'), menu=byId('menu'), dialog=byId('dialog'), query=byId('query')
function toggle(show){side.classList.toggle('visible',show);menu.setAttribute('aria-expanded',String(show))}
menu.onclick=()=>toggle(!side.classList.contains('visible'))
byId('article').onclick=()=>toggle(false)
document.addEventListener('keydown',e=>{if(e.key==='Escape')toggle(false)})
const resume=byId('resume'), prev=get('chapter')
if(resume && /^ch[0-3][0-9]\.html(#s\d+-\d+)?$/.test(prev)){resume.href=prev;resume.hidden=false}
if(/^ch\d\d\.html$/.test(current)){
 const save=()=>put('chapter',current+location.hash)
 save();addEventListener('hashchange',save)
}
function search(){
 const word=query.value.trim().toLowerCase(), area=byId('matches')
 area.replaceChildren()
 if(!word){area.textContent='输入关键词查找正文，也可以直接输入小节号。';return}
 const score=x=>x[2].toLowerCase().startsWith(word+'　')?4:x[2].toLowerCase().includes(word)?3:x[1].toLowerCase().includes(word)?2:x[3].toLowerCase().includes(word)?1:0
 const hits=window.bookIndex.map(x=>[score(x),x]).filter(a=>a[0]).sort((a,b)=>b[0]-a[0])
 area.textContent=hits.length?'共 '+hits.length+' 条。显示最相关的前 '+Math.min(hits.length,40)+' 条。':'没有匹配项，试试更短的词。'
 for(const [, [href,title,section,body]] of hits.slice(0,40)){
   const a=document.createElement('a'),detail=document.createElement('small')
   a.href=href;a.textContent=section
   const pos=Math.max(0,body.toLowerCase().indexOf(word)-20)
   detail.textContent=(title===section?'':title+' · ')+body.slice(pos,pos+80)
   a.append(detail);a.onclick=()=>dialog.close();area.append(a)
 }
}
byId('find').onclick=()=>{toggle(false);dialog.showModal();query.focus();search()}
query.oninput=search
