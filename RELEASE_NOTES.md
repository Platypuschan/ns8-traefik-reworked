Stabile Version 4.2.13 des angepassten Traefik-Moduls für NethServer 8, im Katalog `platypuschan` gelistet. Update von 4.2.12.

- Korrektur zu 4.2.12: Das Runtime-Image heißt jetzt `traefik-reworked-runtime/traefik`, damit NethServer die Variable `TRAEFIK_IMAGE` des Dienstes setzt. In 4.2.12 lief der Dienst deshalb weiter mit dem Upstream-Image. Zusätzlich im Image: aktuelle Alpine-Sicherheitsupdates (busybox, ssl_client).

Stabile Version 4.2.12 des angepassten Traefik-Moduls für NethServer 8, im Katalog `platypuschan` gelistet. Update von 4.2.11.

- Die Traefik-Runtime ist jetzt ein eigenes Image (`traefik-reworked-runtime`): das gepinnte Upstream-Image 3.8.3 plus die aktuellen Alpine-Sicherheitsupdates (busybox, ssl_client). Der Traefik-Prozess selbst ist unverändert.
- Das Image entsteht in der Pipeline bei jedem Kandidaten neu und wird per Digest referenziert.

Geprüft: Python-Tests, Build und QEMU-Update-Test auf Debian 13 und Rocky 9 (Pull Request), Trivy-Analyse des Runtime-Images.

Stabile Version 4.2.11 des angepassten Traefik-Moduls für NethServer 8, im Katalog `platypuschan` gelistet. Update von 4.2.10.

- Traefik-Runtime 3.8.1 → 3.8.3 (Tag und Digest gepinnt).
- Der Upgrade-Hook von Traefik v2 auf v3 (`15upgrade_v3`, `20restart`) ist wieder identisch mit dem Upstream: die zusätzliche Absicherung betraf nur Instanzen mit v2-Konfiguration, die es nicht mehr gibt.

Geprüft: Python-Tests, Build und QEMU-Update-Test auf Debian 13 und Rocky 9 (Pull Request).

Stabile Version 4.2.10 des angepassten Traefik-Moduls für NethServer 8, im Katalog `platypuschan` gelistet. Update von 4.2.9.

- **`client_certificates` entfällt:** Die Route-Option für TLS-Client-Zertifikate (set-route/get-route, TLS-Option `ns8-client-certificates`, Wartepause in `29waitsync`) wird entfernt, weil `idp-reworked` die Zertifikatsanmeldung nicht mehr anbietet. Die Route-API entspricht damit wieder Upstream. Bereits geschriebene Routen werden vom Update nicht verändert; `idp-reworked` ab 0.1.4-rc.10 entfernt seine Zertifikats-Einstellungen selbst. Reihenfolge: zuerst idp-reworked, danach dieses Modul.

Geprüft: Python-Tests (`tests/test_set_route.py`: Route ohne Zertifikatsoptionen, Option in der API nicht mehr vorhanden).

Stabile Version 4.2.9 des angepassten Traefik-Moduls für NethServer 8, im Katalog `platypuschan` gelistet. Update von 4.2.8.

- **Traefik 3.8.1:** Die gebündelte Traefik-Runtime wechselt von 3.7.19 auf 3.8.1 (Image mit Multi-Arch-Digest gepinnt). Die Modulkonfiguration ändert sich nicht; beim Update wird Traefik neu gestartet (kurze Unterbrechung der Routen).

Geprüft: Build, Python-Tests und QEMU-Update-Test auf Debian 13 und Rocky 9 (Core 3.26.2) im Pull Request #17.

Nicht abgedeckt: Live-Test auf einem Produktivknoten.
