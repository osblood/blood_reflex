#!/usr/bin/env bash
# The calls to hero_router for the catalog, again from its schemas. Do it when the router changed a type of them
set -e
cd "$(dirname "$0")/.."
../blood_lib/scripts/calls.py $PWD/server/clients/catalog.blood router_catalog hero_router/services/hero_router/oschemas hero_router catalog:location_list,location_get,location_check,location_rescan,catalog_service_list,catalog_service_list_all,catalog_service_get,catalog_service_wait,catalog_domain_list,catalog_method_list,catalog_domain_openrpc remoting:remote_view_list,remote_router_list_full intent:intent_match
sed -i 's/^namespace router_catalog$/namespace reflex.router_catalog/' server/clients/catalog.blood
