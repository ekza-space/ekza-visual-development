'use strict'
const {images, prompts} = window.EKZA
const $ = s => document.querySelector(s)
const findImage = file => images.find(i => i.file === file)
const findRecipe = id => prompts.find(p => p.id === id)
const labels = {bloom:'Одна капля', swap:'Обмен лицами', keys:'Опорные кадры',cast:'Мимика',model:'Риг',brand:'Знак'}
const modelName = r => r.model.replaceAll('_',' ').replace(/(\d) (\d)$/,'$1.$2')
const viewer = $('#viewer')

function el(tag, text, props = {}) {
  const item = document.createElement(tag)
  if (text !== null) item.textContent = text
  Object.assign(item, props)
  return item
}
const button = (title, onclick) => el('button',title,{onclick})
const link = (title, href) => el('a',title,{href})
const image = (i, full=false) => el('img',null,{src:full?i.file:i.thumb,alt:i.title,loading:full?'eager':'lazy'})
const frame = i => i.frame === undefined ? '' : 'F'+String(i.frame).padStart(3,'0')
function card(i) {
  const card = button(null, () => openImage(i))
  card.className = 'card'
  card.dataset.group = i.group
  const art = el('span',null,{className:'art'})
  art.append(image(i))
  const caption = el('span',i.title,{className:'label'})
  caption.append(el('small',frame(i)))
  card.append(art,caption)
  return card
}

const features = [
  ['bloom','Одна\nкапля','Капля оживляет траву на теле героя. Стоит поделиться ею с соседом, и между островами вспыхивает радуга.',[3,7,9]],
  ['swap','Чьё это\nлицо?','Сначала меняются только лица. Присмотрись к ромашке и оранжевому пуховику. По ним видно, кто остался на своём острове.',[0,2,3]]
]
let story = 0, position = 0
function showStory() {
  const [key,title,copy,indexes] = features[story]
  const roll = images.filter(i => i.group===key)
  $('#title').textContent=title
  $('#summary').textContent=copy
  $('#kicker').textContent='Серия 0'+(story+1)+'   /   EKZA Space'
  $('#switch').textContent = (story ? 'К первой истории' : 'К обмену лицами')+' ↗'
  const chosen = position ? Array.from({length:3},(_,i)=>roll[(position-1+i)%roll.length]) : indexes.map(n=>roll[n])
  $('#strip').replaceChildren(...chosen.map(card))
  $('#folio').textContent=position ? String(position).padStart(2,'0')+' / '+roll.length : 'Выборка'
}
function turn(delta){
  const count = images.filter(i=>i.group===features[story][0]).length+1
  position = (position+count+delta)%count
  showStory()
}
$('#previous').onclick=()=>turn(-1)
$('#next').onclick=()=>turn(1)
$('#switch').onclick=()=>{story=1-story;position=0;showStory();group(features[story][0])}
function group(key) {
  $('#groups').replaceChildren(...Object.entries(labels).map(([id,name])=>{
    const control=button(name,()=>group(id))
    control.setAttribute('aria-pressed',String(id===key))
    return control
  }))
  const list=images.filter(i=>i.group===key)
  $('#quantity').textContent=list.length+' / '+images.length
  $('#grid').replaceChildren(...list.map(card))
}

function openImage(i,r=findRecipe(i.prompt)){
  const art=el('div',null,{className:'large'})
  const photo=link(null,i.file)
  photo.append(image(i,true))
  art.append(photo,link('Полный размер ↗',i.file))
  const description=el('div')
  description.append(el('p',i.note))
  if(i.source) description.append(button('Смотреть в сцене ↗',()=>openImage(findImage(i.source))))
  if (i.downloads) {
    const links=el('div',null,{className:'actions'})
    for (const [label,file] of Object.entries(i.downloads)) {
      links.append(el('a',label+' ↗',{href:file,target:'_blank',rel:'noopener'}))
    }
    description.append(el('h3',i.group==='model'?'Файлы персонажа':'Файлы логотипа'),links)
  }
  if (i.group==='model' && !i.downloads) {
    const links=el('div',null,{className:'actions'})
    links.append(link('Blender ↓',window.EKZA.models.blender),link('GLB ↓',window.EKZA.models.glb),link('Управление',window.EKZA.models.controls))
    description.append(links)
  }
  if(r) {
    const p=r.parameters
    const origin=r.variant_of || r.id
    const variants=prompts.filter(x=>(x.variant_of||x.id)===origin && x.id!==r.id)
    description.append(el('h3',r.title+' · '+p.aspect_ratio),el('span',[r.state==='draft'?'Вариант':'Оригинал',modelName(r),p.resolution,p.duration?p.duration+' с':''].filter(Boolean).join('  /  '),{className:'small'}))
    if(variants.length) {
      const alternatives=el('div',null,{className:'actions'})
      for(const variant of variants) alternatives.append(button((variant.state==='draft'?'Вариант ':'Оригинал ')+variant.parameters.aspect_ratio,()=>openImage(i,variant)))
      description.append(alternatives)
    }
    description.append(el('h3',r.state==='draft'?'Примеры для адаптации':'Входные кадры по порядку'))
    const refs=el('div',null,{className:'refs'})
    r.references.forEach((ref,n)=>{
      const a=link(null,ref.file)
      a.append(image(findImage(ref.file)),document.createTextNode(n+1+' · '+ref.role+(ref.substitute?' *':'')))
      refs.append(a)
    })
    description.append(refs)
    if(r.references.some(ref=>ref.substitute)) description.append(el('p','* Для примера взят синий герой из готовой сцены. Исходный личный референс остался у автора.'))
    if(r.state==='draft') description.append(el('p','Кадр показан для ориентира. Этот вариант промпта ещё не использовался.'))
    const pre=el('pre',r.text)
    const actions=el('div',null,{className:'actions'})
    const copy=button('Копировать промпт',async()=>{
      try{await navigator.clipboard.writeText(r.text);copy.textContent='Скопировано'}
      catch{
        const range=document.createRange()
        range.selectNodeContents(pre)
        getSelection().removeAllRanges()
        getSelection().addRange(range)
        copy.textContent='Текст выделен'
      }
    })
    actions.append(copy,link('TXT ↗',r.text_file))
    if (r.result && r.result!==i.file) actions.append(link('Исходный результат ↗',r.result))
    description.append(actions,pre)
  }
  $('#modal-title').textContent=[labels[i.group],i.title,frame(i)].filter(Boolean).join('   /   ')
  $('#content').replaceChildren(art,description)
  if(!viewer.open) viewer.showModal()
  viewer.scrollTop=0
}
$('#close').onclick=()=>viewer.close()
viewer.onclick=e=>{
  const box=viewer.getBoundingClientRect()
  if(e.target===viewer && (e.clientX<box.left || e.clientX>box.right || e.clientY<box.top || e.clientY>box.bottom)) viewer.close()
}
function search(){
  const query=$('input').value.toLowerCase().trim()
  const list=prompts.filter(r=>{
    if($('#state').value && $('#state').value!==r.state) return false
    if($('#ratio').value && $('#ratio').value!==r.parameters.aspect_ratio) return false
    return [r.title,r.text,r.id,modelName(r)].join(' ').toLowerCase().includes(query)
  })
  $('#matches').textContent=list.length+' / '+prompts.length
  const results=list.map(r=>{
    const base=findRecipe(r.variant_of||r.id)
    const i=base.result?findImage(base.result):images.find(i=>i.prompt===base.id)
    const row=button(null,()=>openImage(i,r))
    row.append(el('span',r.state==='used'?'Оригинал':'Вариант',{className:'small'}),el('span',r.title),el('span',modelName(r),{className:'small minor'}),el('span',r.parameters.aspect_ratio,{className:'small'}))
    return row
  })
  $('#results').replaceChildren(...results)
  if(!list.length) $('#results').append(button('Нет совпадений. Сбросить фильтры ↗',()=>{
    document.querySelectorAll('input,select').forEach(e=>{e.value=''})
    search()
  }))
}
document.querySelectorAll('input,select').forEach(e=>e.addEventListener('input',search))
showStory()
group('bloom')
search()
