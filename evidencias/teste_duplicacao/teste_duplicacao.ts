
export function calcularResumoA(valores: number[]): string { 

  let soma = 0; 

  let maior = valores.length > 0 ? valores[0] : 0; 

  let menor = valores.length > 0 ? valores[0] : 0; 

  for (const v of valores) { 

    soma += v; 

    if (v > maior) { maior = v; } 

    if (v < menor) { menor = v; } 

  } 

  const media = valores.length > 0 ? soma / valores.length : 0; 

  const texto = 'Soma: ' + soma + ' | Maior: ' + maior + ' | Menor: ' + menor + ' | Media: ' + media; 

  return texto.trim(); 

} 


export function calcularResumoB(valores: number[]): string { 

  let soma = 0; 

  let maior = valores.length > 0 ? valores[0] : 0; 

  let menor = valores.length > 0 ? valores[0] : 0; 

  for (const v of valores) { 

    soma += v; 

    if (v > maior) { maior = v; } 

    if (v < menor) { menor = v; } 

  } 

  const media = valores.length > 0 ? soma / valores.length : 0; 

  const texto = 'Soma: ' + soma + ' | Maior: ' + maior + ' | Menor: ' + menor + ' | Media: ' + media; 

  return texto.trim(); 

} 


export function calcularResumoC(valores: number[]): string { 

  let soma = 0; 

  let maior = valores.length > 0 ? valores[0] : 0; 

  let menor = valores.length > 0 ? valores[0] : 0; 

  for (const v of valores) { 

    soma += v; 

    if (v > maior) { maior = v; } 

    if (v < menor) { menor = v; } 

  } 

  const media = valores.length > 0 ? soma / valores.length : 0; 

  const texto = 'Soma: ' + soma + ' | Maior: ' + maior + ' | Menor: ' + menor + ' | Media: ' + media; 

  return texto.trim(); 

} 

