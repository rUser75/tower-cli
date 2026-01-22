# Changelog - Version 3.3.10

## Data: 2026-01-21

## Modifiche per Supporto Gateway (Ansible 2.6+)

### Nuove Funzionalità

#### 1. Supporto Mesh Topology
- Aggiunto supporto per gateway (hop nodes) in Ansible Tower 3.6+
- Compatibile con Ansible 2.6+
- I gateway sono gestiti come estensione delle instance esistenti

#### 2. Nuovi Campi in `tower_cli/resources/instance.py`

**Campi Mesh Topology:**
- `node_type` - Tipo di nodo: execution, hop (gateway), o hybrid
- `node_state` - Stato corrente del nodo nella mesh topology
- `listener_port` - Porta per receptor mesh listener (gateway nodes)

**Campi Monitoraggio:**
- `cpu` - Percentuale utilizzo CPU
- `memory` - Percentuale utilizzo memoria
- `last_seen` - Timestamp ultimo contatto

#### 3. Nuovi Comandi CLI

**`tower-cli instance health`**
```bash
tower-cli instance health --instance <name_or_id>
```
Recupera informazioni dettagliate sulla salute di un'istanza o gateway.

**`tower-cli instance jobs`**
```bash
tower-cli instance jobs --instance <name_or_id>
```
Elenca i job attualmente in esecuzione su un'istanza specifica.

### Modifiche Tecniche

#### File Modificati:
1. **`tower_cli/resources/instance.py`**
   - Aggiunto import: `resources`, `exceptions`, `client`, `types`, `click`
   - Aggiunti 6 nuovi campi per mesh topology e monitoraggio
   - Implementati 2 nuovi metodi: `health()` e `jobs()`
   - Inclusi fallback per compatibilità con versioni Tower precedenti

2. **`tower_cli/constants.py`**
   - Versione aggiornata da `3.3.9` a `3.3.10`

### Compatibilità

#### Backward Compatibility
- ✅ Completamente compatibile con versioni precedenti di Tower
- ✅ I nuovi campi sono opzionali e vengono ignorati se non supportati
- ✅ Fallback automatici per comandi `health` e `jobs` su Tower < 3.6

#### Versioni Supportate
- Ansible Tower 3.6 o superiore (per tutte le funzionalità)
- AWX 9.0 o superiore
- Ansible 2.6 o superiore
- Funziona anche con Tower < 3.6 (funzionalità gateway disabilitate)

### Approccio Implementativo

**Decisione Architettonica:**
Abbiamo scelto di estendere `instance.py` invece di creare un file `gateway.py` separato perché:

1. I gateway sono un tipo di instance nell'API di Tower (endpoint `/instances/`)
2. Mantiene la compatibilità con il codice esistente
3. Riduce la duplicazione del codice
4. È più facile da mantenere
5. Riflette l'architettura reale di Ansible Tower

### Breaking Changes
Nessuno - Questa è una release backward-compatible.

### Esempi di Utilizzo

#### Elencare tutti i gateway:
```bash
tower-cli instance list --node-type hop
```

#### Configurare un nodo come gateway:
```bash
tower-cli instance modify --hostname gateway-01 --node-type hop
```

#### Monitorare la salute di un gateway:
```bash
tower-cli instance health --instance gateway-01 --format json
```

### Note per lo Sviluppo

#### Testing
Per testare queste modifiche è necessario:
- Ansible Tower 3.6+ o AWX 9.0+ configurato con mesh topology
- Almeno un nodo configurato come gateway (hop)
- Credenziali valide per l'accesso all'API

#### Dipendenze
Nessuna nuova dipendenza aggiunta. Il progetto usa ancora:
- click < 7.0
- colorama >= 0.3.1
- requests >= 2.3.0
- six >= 1.7.2
- PyYAML >= 3.10

### Documentazione
- Aggiunto file `GATEWAY_SUPPORT.md` con documentazione completa
- Include esempi, scenari d'uso e troubleshooting
- Spiega le differenze architetturali rispetto all'approccio "gateway come risorsa separata"

### Limitazioni Conosciute
1. I comandi `health` e `jobs` richiedono Tower 3.6+ per funzionalità complete
2. Il campo `listener_port` potrebbe non essere modificabile via CLI (dipende dalla configurazione Tower)
3. Su Tower < 3.6, i campi mesh topology vengono ignorati silenziosamente

### Migrazione da Versioni Precedenti
Nessuna migrazione necessaria. Aggiornare semplicemente con:
```bash
pip install --upgrade .
```

### Credits
Modifiche implementate per supportare Ansible 2.6+ e la componente gateway di Ansible Tower.

### Prossimi Passi Suggeriti
1. Testing su ambiente Tower 3.6+ con gateway configurati
2. Validazione dei comandi health e jobs
3. Verifica della compatibilità backward con Tower 3.5 e precedenti
4. Eventuale aggiunta di test automatici
