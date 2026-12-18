/* STL : réutiliser des onglets et des diapos des chapitres de spé */
window.STL={
 tab(C,id,o){const t=C.tabs.find(x=>x.id===id);if(!t)throw Error('onglet absent : '+id);return Object.assign({},t,o||{})},
 sl(C,id,...ix){const t=C.tabs.find(x=>x.id===id);if(!t)throw Error('onglet absent : '+id);return ix.length?ix.map(i=>{if(!t.slides[i])throw Error('diapo absente : '+id+' '+i);return t.slides[i]}):t.slides.slice()}};
