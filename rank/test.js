let e={};for(let k of ['fall','deck','group','search','cards','caption'])e[k]={selectedIndex:0,value:'',add:()=>{}}
let document={getElementById:k=>e[k]},Option=function(){}
eval(require('fs').readFileSync('Helmet-screen.html','utf8').split('<script>')[1].split('</script>')[0]+';for(let i=0;i<6;i++){e.fall.selectedIndex=i%3;e.deck.selectedIndex=i%2;render();if(e.cards.innerHTML.split("<article>").length!==242||/NaN|undefined/.test(e.cards.innerHTML))throw Error()}e.search.value="Z-One";render();if(e.cards.innerHTML.split("<article>").length!==2)throw Error()')
