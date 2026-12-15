// A selection inside a <pre> can lose its final newline in a plain-text copy.
for (const button of document.querySelectorAll('figcaption button')) {
  button.hidden = false
  const figure = button.closest('figure')
  const code = figure.querySelector('code')
  button.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(code.textContent)
      button.textContent = 'Copied'
    } catch {
      let box = figure.querySelector('textarea')
      if (!box) {
        box = document.createElement('textarea')
        box.readOnly = true
        box.setAttribute('aria-label', 'Selected listing. Use your device’s Copy command.')
        box.spellcheck = false
        figure.querySelector('figcaption').after(box)
        box.addEventListener('keydown', e => {
          if (e.key === 'Escape') { box.hidden = true; button.focus() }
        })
      }
      box.value = code.textContent
      box.hidden = false
      box.focus()
      box.select()
      button.textContent = 'Selected · use Copy'
    }
    setTimeout(() => { button.textContent = 'Copy' }, 2600)
  })
}
