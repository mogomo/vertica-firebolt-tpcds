#!/usr/bin/env bash
# Block outgoing traffic of the Firebolt Core container while it runs (telemetry is
# also off in its configuration; this proves nothing leaves the machine).
#
#   scripts/firebolt/firewall.sh on|off|status
#
# Docker runs only for this benchmark (server.sh starts and stops it), and the
# container is on the default bridge docker0. Rules, each tagged with the comment
# below so "off" removes exactly these and nothing else:
#   DOCKER-USER (forwarded traffic): a NEW connection from docker0 to any other
#       interface is logged (prefix "fbtpcds-out: ", rate limited) and dropped
#   INPUT (traffic to the host itself): a NEW connection from docker0 is logged and dropped
# Answers to the client's requests on 127.0.0.1:$FB_PORT are not affected: those
# connections are opened by the host, so the container's packets are ESTABLISHED.
# "on" is called by server.sh after Docker starts and before the container starts,
# so there is no window at container start. "status" prints the rules with their
# packet counters (saved into the results folder of every Firebolt run).
set -euo pipefail
TAG=fbtpcds-telemetry-block
IPT=(sudo iptables -w 10)

rules() {   # chain, then the rule arguments (without -A/-D/-C)
    cat <<EOF
DOCKER-USER -i docker0 ! -o docker0 -m conntrack --ctstate NEW -m limit --limit 6/min -j LOG --log-prefix fbtpcds-out:  -m comment --comment $TAG
DOCKER-USER -i docker0 ! -o docker0 -m conntrack --ctstate NEW -m comment --comment $TAG -j DROP
INPUT -i docker0 -m conntrack --ctstate NEW -m limit --limit 6/min -j LOG --log-prefix fbtpcds-out:  -m comment --comment $TAG
INPUT -i docker0 -m conntrack --ctstate NEW -m comment --comment $TAG -j DROP
EOF
}

remove_all() {   # every rule carrying the tag, in both chains
    local chain line
    for chain in DOCKER-USER INPUT; do
        { "${IPT[@]}" -S "$chain" 2>/dev/null | grep -F -- "--comment $TAG" || true; } | while read -r line; do
            # "-A CHAIN args" -> "-D CHAIN args"
            eval "${IPT[*]} -D ${line#-A }"
        done
    done
}

case "${1:-status}" in
    on)
        "${IPT[@]}" -S DOCKER-USER >/dev/null 2>&1 || { echo "no DOCKER-USER chain: start Docker first" >&2; exit 1; }
        remove_all
        # inserted at the top, in reverse order so the LOG rule comes before its DROP
        rules | tac | while read -r chain args; do
            eval "${IPT[*]} -I $chain 1 $args"
        done
        echo "outgoing traffic of docker0 blocked (rules tagged $TAG)" ;;
    off)
        remove_all
        echo "rules tagged $TAG removed" ;;
    status)
        for chain in DOCKER-USER INPUT; do
            "${IPT[@]}" -L "$chain" -v -n -x 2>/dev/null | grep -F "$TAG" | sed "s/^/$chain /" || true
        done ;;
    *)  sed -n '2,4p' "$0" | sed 's/^# \{0,1\}//'; exit 1 ;;
esac
