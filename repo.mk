# blood_reflex: the contract is that of hero_reflex, the service has a name of its own
# The program is hreflex (server/): the server and the command line. The service keeps the name blood_reflex.
NAME     = hreflex
CONTRACT = hero_reflex

##@ blood_reflex
.PHONY: contract
# Flows that only the lab tester of hero_reflex used.
LAB_FLOWS = cache_probe_run cache_suite_metrics cache_ns_reset coord_plan_probe coord_run_probe coord_sessions_overview coord_batch_suite
contract: ## Copy the contract again from ../hero_reflex. Commit it by itself
	@rsync -a --delete --exclude=/oschema --exclude=/happs --exclude=/happs2 $(LAB_FLOWS:%=--exclude=/flows/%) ../hero_reflex/services/hero_reflex/ services/hero_reflex/
	@git status --short services

RUST_KEPT = $(HOME)/hero/var/hero_reflex_rust
IN_PLACE  = $(HOME)/hero/var/blood_reflex/in_place
.PHONY: take-over swap give-back
take-over: release swap ## Put it in the place of hero_reflex, on the same files. A Rust program and a copy of the rows are kept. Again later: installs a new version

# hreflex itself serves as hero_reflex: no program of the old name is left. For another user: sudo env HOME=/root make swap BIN=/root/hero/bin
swap:
	@test -x target/$(NAME)
	@mkdir -p -m 700 $(RUST_KEPT) $(HOME)/hero/var/blood_reflex
	@# Out under its own name, before the note gives it the other one.
	@if [ ! -e $(IN_PLACE) ] && [ -x $(BIN)/$(NAME) ]; then $(BIN)/$(NAME) --stop; $(BIN)/$(NAME) --delete; fi
	@# The program of the old name goes out. What Rust left is kept, with its rows: a later time does not write over it.
	@if [ -x $(BIN)/hero_reflex ]; then set -e; \
	    $(BIN)/hero_reflex --stop; $(BIN)/hero_reflex --delete; \
	    if $(BIN)/hero_reflex --help 2>&1 | grep -q "written in Blood"; then mv -f $(BIN)/hero_reflex $(RUST_KEPT)/hero_reflex_blood; else \
	        cp -p $(HOME)/hero/var/osis/hero_reflex.sqlite* $(HOME)/hero/var/osis/hero_logger.sqlite* $(HOME)/hero/var/hero_reflex/plan.key $(RUST_KEPT)/; \
	        mv -f $(BIN)/hero_reflex $(RUST_KEPT)/hero_reflex; fi; \
	elif [ -e $(IN_PLACE) ] && [ -x $(BIN)/$(NAME) ]; then $(BIN)/$(NAME) --stop; fi
	@touch $(IN_PLACE)
	@cp target/$(NAME) $(BIN)/$(NAME).new && mv -f $(BIN)/$(NAME).new $(BIN)/$(NAME)
	@rm -f $(HOME)/hero/var/sockets/local/hero_reflex/rpc.sock
	@$(BIN)/$(NAME) --start

give-back: ## Put the kept Rust program back, on the rows as they are now
	@test -x $(RUST_KEPT)/hero_reflex
	@$(BIN)/$(NAME) --stop; $(BIN)/$(NAME) --delete
	@rm -f $(IN_PLACE)
	@cp -p $(RUST_KEPT)/hero_reflex $(BIN)/hero_reflex.new && mv -f $(BIN)/hero_reflex.new $(BIN)/hero_reflex
	@$(BIN)/hero_reflex --start

.PHONY: clients
clients: ## The calls to hero_router for the catalog, again from its schemas. Do it when the router changed a type of them
	@../blood_lib/scripts/calls.py $(CURDIR)/server/clients/catalog.blood router_catalog hero_router/services/hero_router/oschemas hero_router catalog:location_list,location_get,location_check,location_rescan,catalog_service_list,catalog_service_list_all,catalog_service_get,catalog_service_wait,catalog_domain_list,catalog_method_list,catalog_domain_openrpc remoting:remote_view_list,remote_router_list_full intent:intent_match
	@sed -i 's/^namespace router_catalog$$/namespace reflex.router_catalog/' server/clients/catalog.blood

.PHONY: manual
manual: ## The manual, from docs/blood_reflex_manual to ebook/. It needs hdocs (blood_doc_generator)
	@hdocs build docs/blood_reflex_manual -f ebook --strict -o ebook --output-name blood-reflex
