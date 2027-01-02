#!/usr/bin/env bash
# take-over, without building first. For another user: sudo env HOME=/root PATH_BIN=/root/hero/bin scripts/swap.sh
set -e
cd "$(dirname "$0")/.."
bin=${PATH_BIN:-$HOME/hero/bin}
test -x target/hreflex
mkdir -p -m 700 $HOME/hero/var/hero_reflex_rust $HOME/hero/var/blood_reflex
# Out under its own name, before the note gives it the other one.
(
    set +e
    if [ ! -e $HOME/hero/var/blood_reflex/in_place ] && [ -x $bin/hreflex ]; then
        $bin/hreflex --stop
        $bin/hreflex --delete
    fi
)
# The program of the old name goes out. What Rust left is kept, with its rows: a later time does not write over it.
(
    set +e
    if [ -x $bin/hero_reflex ]; then
        set -e
        $bin/hero_reflex --stop
        $bin/hero_reflex --delete
        if $bin/hero_reflex --help 2>&1 | grep -q "written in Blood"; then
            mv -f $bin/hero_reflex $HOME/hero/var/hero_reflex_rust/hero_reflex_blood
        else
            cp -p $HOME/hero/var/osis/hero_reflex.sqlite* $HOME/hero/var/osis/hero_logger.sqlite* $HOME/hero/var/hero_reflex/plan.key $HOME/hero/var/hero_reflex_rust/
            mv -f $bin/hero_reflex $HOME/hero/var/hero_reflex_rust/hero_reflex
        fi
    elif [ -e $HOME/hero/var/blood_reflex/in_place ] && [ -x $bin/hreflex ]; then
        $bin/hreflex --stop
    fi
)
touch $HOME/hero/var/blood_reflex/in_place
cp target/hreflex $bin/hreflex.new
mv -f $bin/hreflex.new $bin/hreflex
rm -f $HOME/hero/var/sockets/local/hero_reflex/rpc.sock
$bin/hreflex --start
