#!/usr/bin/env bash
# Put the kept Rust program back, on the rows as they are now
set -e
cd "$(dirname "$0")/.."
bin=${PATH_BIN:-$HOME/hero/bin}
test -x $HOME/hero/var/hero_reflex_rust/hero_reflex
(
    set +e
    $bin/hreflex --stop
    $bin/hreflex --delete
)
rm -f $HOME/hero/var/blood_reflex/in_place
cp -p $HOME/hero/var/hero_reflex_rust/hero_reflex $bin/hero_reflex.new
mv -f $bin/hero_reflex.new $bin/hero_reflex
$bin/hero_reflex --start
