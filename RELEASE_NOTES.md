Stabile Version 4.2.9 des angepassten Traefik-Moduls für NethServer 8, im Katalog `platypuschan` gelistet. Update von 4.2.8.

- **Traefik 3.8.1:** Die gebündelte Traefik-Runtime wechselt von 3.7.19 auf 3.8.1 (Image mit Multi-Arch-Digest gepinnt). Die Modulkonfiguration ändert sich nicht; beim Update wird Traefik neu gestartet (kurze Unterbrechung der Routen).

Geprüft: Build, Python-Tests und QEMU-Update-Test auf Debian 13 und Rocky 9 (Core 3.26.2) im Pull Request #17.

Nicht abgedeckt: Live-Test auf einem Produktivknoten.
