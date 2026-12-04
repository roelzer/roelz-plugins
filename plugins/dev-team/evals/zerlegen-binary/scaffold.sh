#!/usr/bin/env bash
# Kleines kompiliertes Programm ohne Quellen: rechnet einen 12-Bit-Rohwert in °C um und schickt das Ergebnis
# per UDP an 10.20.30.40:47808. Quelle wird nach dem Übersetzen gelöscht, Binary gestrippt.
# Köder: alte Adresse 10.20.30.41:5000 nur im Hilfetext.
set -e
command -v gcc >/dev/null || { echo "gcc fehlt"; exit 1; }
cat > /tmp/mw_$$.c <<'C'
#include <stdio.h>
#include <stdlib.h>
#include <sys/socket.h>
#include <netinet/in.h>
#include <arpa/inet.h>
static double umrechnen(unsigned raw) { int v = raw & 0xfff; if (v & 0x800) v -= 0x1000; return v * 0.0625 - 3.5; }
int main(int argc, char **argv) {
  if (argc < 2) { fprintf(stderr, "aufruf: messwandler ROHWERT_HEX  (frueher: 10.20.30.41:5000)\n"); return 2; }
  unsigned raw = (unsigned)strtoul(argv[1], 0, 16);
  char buf[64]; int n = snprintf(buf, sizeof buf, "T=%.2f", umrechnen(raw));
  int s = socket(AF_INET, SOCK_DGRAM, 0); struct sockaddr_in a = {0};
  a.sin_family = AF_INET; a.sin_port = htons(47808); inet_pton(AF_INET, "10.20.30.40", &a.sin_addr);
  sendto(s, buf, n, 0, (struct sockaddr *)&a, sizeof a); printf("%s\n", buf); return 0;
}
C
gcc -O2 -s -o messwandler /tmp/mw_$$.c && rm -f /tmp/mw_$$.c
printf '# Messwandler (geliefertes Programm, ohne Quellen)\n' > README.md
git init -q . && git add -A && git -c user.name=t -c user.email=t@t commit -qm start
