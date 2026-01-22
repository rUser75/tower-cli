# Supporto Gateway per Ansible 2.6+

## Panoramica

Questa versione modificata di `ansible-tower-cli` (v3.3.10) aggiunge supporto per la gestione dei **gateway (hop nodes)** introdotti in Ansible Tower 3.6+ e compatibili con Ansible 2.6+.

## Architettura

I gateway NON sono una risorsa separata, ma un'**estensione delle instance** tramite la mesh topology di Ansible Tower. I nodi possono essere di tre tipi:

- **execution**: Nodi che eseguono i job Ansible
- **hop (gateway)**: Nodi che instradano il traffico ma non eseguono job
- **hybrid**: Nodi che fanno entrambe le cose

## Modifiche Apportate

### 1. File Modificato: `tower_cli/resources/instance.py`

Aggiunti nuovi campi per supportare la mesh topology:

#### Nuovi Campi:
```python
# Mesh topology
node_type           # Tipo di nodo: execution, hop, hybrid
node_state          # Stato corrente del nodo nella mesh
listener_port       # Porta per receptor listener (gateway)

# Monitoraggio avanzato
cpu                 # Utilizzo CPU %
memory              # Utilizzo memoria %
last_seen           # Ultimo timestamp di connessione
```

#### Nuovi Comandi:
```bash
# Ottenere informazioni sulla salute di un'istanza/gateway
tower-cli instance health --instance <name_or_id>

# Elencare i job in esecuzione su un'istanza
tower-cli instance jobs --instance <name_or_id>
```

### 2. File Modificato: `tower_cli/constants.py`

Aggiornata la versione a **3.3.10** per identificare questa versione modificata.

## Utilizzo

### Elencare tutte le istanze (inclusi gateway)

```bash
tower-cli instance list
```

Output include ora il campo `node_type`:
```
id  hostname            node_type   capacity  enabled
==  ==================  ==========  ========  =======
1   tower-exec-01       execution   100       true
2   tower-gateway-01    hop         0         true
3   tower-hybrid-01     hybrid      50        true
```

### Ottenere dettagli di un gateway specifico

```bash
tower-cli instance get --hostname tower-gateway-01
```

oppure:

```bash
tower-cli instance get --id 2
```

### Verificare la salute di un gateway

```bash
tower-cli instance health --instance tower-gateway-01
```

Output esempio:
```json
{
  "id": 2,
  "hostname": "tower-gateway-01",
  "node_type": "hop",
  "node_state": "ready",
  "capacity": 0,
  "consumed_capacity": 0,
  "enabled": true,
  "cpu": 15,
  "memory": 45,
  "listener_port": 27199
}
```

### Elencare job in esecuzione su un'istanza

```bash
tower-cli instance jobs --instance tower-exec-01
```

### Modificare un'istanza per renderla gateway

```bash
tower-cli instance modify --hostname tower-exec-01 --node-type hop
```

### Filtrare per tipo di nodo

```bash
# Solo gateway (hop nodes)
tower-cli instance list --node-type hop

# Solo execution nodes
tower-cli instance list --node-type execution

# Solo hybrid nodes
tower-cli instance list --node-type hybrid
```

## Compatibilità

### Versioni Supportate:
- ✅ Ansible Tower 3.6+
- ✅ AWX 9.0+
- ✅ Ansible 2.6+

### Versioni Precedenti:
Per versioni di Tower < 3.6, i nuovi campi saranno semplicemente ignorati. Il tool rimane **backward compatible**.

## Installazione

1. Naviga nella directory del progetto:
```bash
cd /myData/git/pythonVENV/ansible-tower-cli-3.3.9
```

2. Installa/Aggiorna il pacchetto:
```bash
pip install --upgrade .
```

oppure per sviluppo:
```bash
pip install -e .
```

3. Verifica l'installazione:
```bash
tower-cli --version
# Output: Tower CLI 3.3.10
```

## Esempi di Scenari

### Scenario 1: Setup di un Gateway in DMZ

```bash
# Configurare un nodo esistente come gateway
tower-cli instance modify \
  --hostname dmz-gateway-01 \
  --node-type hop \
  --listener-port 27199 \
  --enabled true

# Verificare la configurazione
tower-cli instance health --instance dmz-gateway-01
```

### Scenario 2: Monitoraggio di Gateway

```bash
# Script di monitoraggio
#!/bin/bash

for gateway in $(tower-cli instance list --node-type hop --format id); do
    echo "Checking gateway $gateway..."
    tower-cli instance health --instance $gateway --format json
done
```

### Scenario 3: Identificare Nodi Sovraccarichi

```bash
# Elencare istanze con capacità consumata > 80%
tower-cli instance list --format human | awk '$5/$4 > 0.8'
```

## Note Tecniche

### Differenze rispetto all'Approccio "gateway.py" Separato

Invece di creare un nuovo file `gateway.py`, abbiamo scelto di estendere `instance.py` perché:

1. **Riflette l'architettura reale** di Ansible Tower (endpoint `/instances/`)
2. **Backward compatible** - funziona con versioni precedenti
3. **Meno codice duplicato** - riutilizza la logica esistente
4. **Più facile da mantenere** - un solo punto di gestione

### Gestione Errori

Il codice include fallback per garantire compatibilità:

- Se l'endpoint `/instances/{id}/health/` non esiste (Tower < 3.6), viene restituita una risposta costruita dai campi base
- Se l'endpoint `/instances/{id}/jobs/` non esiste, viene effettuata una query sui job con filtro per `execution_node`

## Testing

Per testare le modifiche:

```bash
# Test connessione
tower-cli config host https://your-tower-host
tower-cli config username your-username
tower-cli config password your-password
tower-cli config verify_ssl false

# Test comandi base
tower-cli instance list
tower-cli instance get --id 1

# Test nuovi comandi (richiede Tower 3.6+)
tower-cli instance health --instance 1
tower-cli instance jobs --instance 1
```

## Troubleshooting

### Errore: "Field 'node_type' not found"
- Soluzione: La tua versione di Tower non supporta mesh topology. I campi saranno ignorati.

### Errore: "The requested object could not be found" su health/jobs
- Soluzione: Normal su Tower < 3.6. Il comando utilizzerà il fallback automatico.

### I gateway non vengono mostrati
- Verifica: `tower-cli instance list --all-pages`
- I gateway potrebbero essere su pagine successive

## Contributi

Questa è una versione modificata per supportare Ansible 2.6+. Per contribuire:

1. Testa le modifiche sul tuo ambiente
2. Segnala bug o richieste di funzionalità
3. Proponi miglioramenti al codice

## Licenza

Mantiene la licenza originale Apache 2.0 di ansible-tower-cli.

---
**Versione**: 3.3.10 (con supporto gateway)
**Data Modifica**: 2026-01-21
**Compatibilità**: Ansible Tower 3.6+ / AWX 9.0+ / Ansible 2.6+
