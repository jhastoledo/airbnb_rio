# Airbnb Rio: o que define o preço de uma diária

## O que define o preço de uma diária no Rio

1. **Tamanho é o fator nº 1** (efeito típico de ±31%). Cada quarto a mais, até o quarto, soma de 25 a 35 pontos percentuais. Depois disso, o efeito satura. Banheiros e capacidade completam o quadro.
2. **Localização é o fator nº 2** (±23%), e o prêmio é muito concentrado. O "pé na areia" vale até +30%, mas o efeito some entre 500 m e 1 km da orla. Na mediana, o mesmo imóvel custa cerca de 2 vezes mais no Leblon (+55%) do que no Centro (−26%).
3. **Poucas amenidades movem o preço:** piscina (até +25%) e estacionamento (até +14%). As outras quase se anulam, e o conjunto das 96 vale ±14%.
4. **O aluguel mensal é outro mercado:** com mínimo de 30 noites, a diária cai de 20% a 30%.
5. **O tipo de quarto separa os segmentos:** ter banheiro compartilhado tira de 10% a 30%, e não ser o imóvel inteiro tira até 27%.
6. **Superhosts cobram menos** que os outros anfitriões, mesmo com o mesmo número de quartos. É uma associação, não uma causa.

## Quanto confiar no modelo

- **A previsão é confiável entre R$ 100 e R$ 3 mil previstos:** viés mediano de +3% a +6%, com erro típico de 24% a 36%. Fora dessa faixa, o modelo viu poucos anúncios.
- **Funciona melhor para imóveis inteiros** (erro de 25%) do que para quartos privados (37%) e compartilhados (44%, que ele superestima em 26%).
- **Em anúncios com preço validado** (ao menos uma avaliação), o erro típico é de 25% e o RMSLE, de 0,444.

## Usos possíveis

- **Sugerir o preço de um anúncio novo**, com uma faixa de cerca de ±25% em torno da previsão. Esse é o cenário para o qual o modelo foi treinado: anúncios sem histórico.
- **Detectar preços anômalos:** um anúncio cujo preço está 3x ou mais acima do previsto é, na maioria das vezes, um preço de bloqueio ou um anúncio abandonado. São 4% do teste, e eles concentram 38% do erro.

## Limitações e próximos passos

- **O alvo é o preço anunciado, não o praticado.** Preços de bloqueio e cadastros errados ficam no dado e inflam o erro.
- **Faltam informações que pesam no preço:** as fotos, a qualidade do imóvel, as avaliações (fora do cenário de anúncio novo) e a sazonalidade (Réveillon, Carnaval).
- **A perda Huber** ganhou de forma consistente (cerca de 0,5% no RMSLE) e entra se o modelo for retreinado.
