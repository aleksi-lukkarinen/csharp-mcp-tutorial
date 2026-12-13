for(const button of document.querySelectorAll('figcaption button')){
  button.hidden=false
  button.addEventListener('click',async()=>{
    const code=button.closest('figure').querySelector('code')
    try{
      await navigator.clipboard.writeText(code.textContent)
      button.textContent='Copied'
    }catch{
      const range=document.createRange()
      range.selectNodeContents(code)
      const selection=getSelection()
      selection.removeAllRanges()
      selection.addRange(range)
      button.textContent='Selected · use Copy'
    }
    setTimeout(()=>button.textContent='Copy',2600)
  })
}
