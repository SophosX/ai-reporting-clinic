# University API Setup - Konfigurationsanleitung

## 🎓 Neue University API Integration

Die Anwendung wurde erweitert, um den neuen API-Endpunkt der Universität zu unterstützen: **https://api.truhn.ai**

## 📝 Konfiguration des API-Schlüssels

### Schritt 1: .env Datei bearbeiten

Öffnen Sie die Datei `/var/www/ai_reporting/backend/.env` und fügen Sie folgende Einstellungen hinzu:

```bash
# AI Provider auf "uni" setzen
AI_PROVIDER=uni

# University API Konfiguration
UNI_API_KEY=IHR_API_SCHLÜSSEL_VON_DER_UNI
UNI_API_ENDPOINT=https://api.truhn.ai
UNI_API_MODEL=gpt-5
```

### Schritt 2: API-Schlüssel eintragen

Ersetzen Sie `IHR_API_SCHLÜSSEL_VON_DER_UNI` mit dem tatsächlichen API-Schlüssel, den Sie von der Universität erhalten haben.

**Wichtig:** Der API-Schlüssel sollte geheim gehalten werden und niemals in Git committed werden!

## 🔧 Umschalten zwischen verschiedenen AI-Providern

Sie können jederzeit zwischen drei verschiedenen AI-Providern wechseln:

### 1. University API (NEU)
```bash
AI_PROVIDER=uni
UNI_API_KEY=ihr-uni-api-schlüssel
```

### 2. Azure OpenAI
```bash
AI_PROVIDER=azure
AZURE_OPENAI_API_KEY=ihr-azure-schlüssel
AZURE_OPENAI_ENDPOINT=https://ihre-ressource.openai.azure.com/
```

### 3. Standard OpenAI
```bash
AI_PROVIDER=openai
OPENAI_API_KEY=sk-ihr-openai-schlüssel
```

## 🧪 Testen der Konfiguration

Nach dem Eintragen des API-Schlüssels können Sie die Verbindung testen:

```bash
cd /var/www/ai_reporting/backend
source venv/bin/activate
python test_uni_api.py
```

Das Test-Skript prüft:
- ✅ Ob die Konfiguration korrekt ist
- ✅ Ob die Verbindung zum API-Endpunkt funktioniert
- ✅ Ob Berichte generiert werden können

## 🚀 Server neu starten

Nach der Konfiguration muss der Server neu gestartet werden:

```bash
# Server neu starten (HUP Signal)
ps aux | grep -E "gunicorn.*app.main:app.*127.0.0.1:8000" | grep -v grep | awk '{print $2}' | xargs -r kill -HUP

# Oder vollständiger Neustart
sudo systemctl restart ai-reporting-backend
```

## 📊 Vorteile der University API

- **Datenschutz**: Daten bleiben im universitären Umfeld
- **Compliance**: Erfüllt universitäre Datenschutzrichtlinien
- **Performance**: Optimiert für medizinische Anwendungen
- **Support**: Direkter Support durch die Universität

## ❓ Troubleshooting

### API funktioniert nicht?

1. **API-Schlüssel prüfen**: Ist der Schlüssel korrekt eingetragen?
2. **Provider prüfen**: Ist `AI_PROVIDER=uni` gesetzt?
3. **Logs prüfen**: `tail -f /var/www/ai_reporting/backend/logs/backend.log`
4. **Test ausführen**: `python test_uni_api.py`

### Fehler: "University API key is not configured"

→ Der API-Schlüssel fehlt in der .env Datei. Bitte UNI_API_KEY eintragen.

### Fehler: "403 Forbidden" oder "401 Unauthorized"

→ Der API-Schlüssel ist ungültig. Bitte korrekten Schlüssel von der Uni anfragen.

## 📞 Support

Bei Fragen zur API wenden Sie sich an:
- Technischer Support der Universität
- API-Dokumentation: https://api.truhn.ai/docs (falls verfügbar)

---

**Letzte Aktualisierung:** August 2025
**Version:** 1.0