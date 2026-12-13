# Aritmetica sui valori indicati

La skill non calcola contributi, quote a carico del beneficiario, fabbisogni né importi che l'autorità riconoscerà. Può mostrare **aritmetica** (somma, differenza, prodotto, rapporto) fra valori già presenti nella scheda, ciascuno dichiarato dall'utente o letto in un testo incollato, con la formula, gli operandi e il risultato ricalcolato dal validatore. Il risultato è un numero sui valori indicati, non un esito.

## Regole

1. **Operandi**: solo id di `parametri` o di `voci` con stato DICHIARATO o VERIFICATO e con `numero`, oppure id di un'operazione **precedente** della stessa scheda. Nessuna costante, nessun tasso o importo aggiunto, nessun valore in conflitto, da confermare o PROPOSTA.
2. **Somma e differenza**: solo fra voci di budget (o somme di voci), con la stessa unità. Un parametro della call (tasso, budget del topic, massimale) non si somma a una voce.
3. **Prodotto**: al massimo una percentuale fra gli operandi (la percentuale vale come frazione: 20 percentuale × 400.000 euro = 80.000).
4. **Rapporto**: due operandi, divisore diverso da zero.
5. **Descrizione**: dice che è aritmetica sui valori indicati e quali operandi usa («aritmetica sui valori indicati: percentuale p2 letta per la somma a1»); mai «contributo», «grant», «cofinanziamento», «fabbisogno», «quota UE», «spettante», «stimato».
6. **Nessuna operazione** in una scheda bloccata.

## Che cosa l'aritmetica non dice

- Non dice che le voci sono costi ammissibili né che la base di una percentuale è quella giusta: lo dice il testo della call, che l'utente legge.
- Non applica massimali, arrotondamenti, regole di cumulo o di non profitto.
- Non dice quanto l'organizzazione riceverà né quanto metterà di tasca propria.
- Non usa tassi «tipici» o «standard»: un tasso entra solo se è letto nel testo incollato o detto dall'utente (e allora resta aperto finché non si legge).

## Mostrare l'aritmetica

Dalla cartella della skill: `python3 scripts/show_arithmetic.py scheda.json`. Lo script valida prima la scheda (se non è valida stampa gli errori ed esce con 1) e poi stampa, per ogni operazione, la formula con gli id, il risultato con l'avvertenza «aritmetica sui valori indicati, non un contributo spettante», e per ciascun operando il numero, il valore come scritto o detto, lo stato e la fonte. Non aggiunge valori e non trasmette dati.

Esempio sui dati inventati di [`example-financial-checker.json`](example-financial-checker.json):

```
a1: v1 + v2 = 400.000,00 (aritmetica sui valori indicati, non un contributo spettante)
a2: p2 × a1 = 80.000,00 (aritmetica sui valori indicati, non un contributo spettante)
a3: p1 × a1 = 240.000,00 (aritmetica sui valori indicati, non un contributo spettante)
```
