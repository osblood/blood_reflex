# blood_reflex: the contract is that of hero_reflex, the service has a name of its own
# The program is hreflex (server/): the server and the command line. The service keeps the name blood_reflex.
NAME     = hreflex
CONTRACT = hero_reflex

##@ blood_reflex
.PHONY: contract
contract: ## Copy the contract again from ../hero_reflex. Commit it by itself
	@rsync -a --delete --exclude=/oschema ../hero_reflex/services/hero_reflex/ services/hero_reflex/
	@git status --short services

RUST_KEPT = $(HOME)/hero/var/hero_reflex_rust
.PHONY: take-over give-back
take-over: release ## Put it in the place of hero_reflex, on the same files. The Rust program and a copy of the rows are kept
	@mkdir -p $(RUST_KEPT)
	@# Only the Rust program is kept, never an earlier one of ours.
	@$(BIN)/hero_reflex --help 2>&1 | grep -q "written in Blood" || cp -p $(BIN)/hero_reflex $(RUST_KEPT)/hero_reflex
	@$(BIN)/hero_reflex --stop
	@for f in hero_reflex hero_logger; do cp -p $(HOME)/hero/var/osis/$$f.sqlite* $(RUST_KEPT)/; done
	@cp -p $(HOME)/hero/var/hero_reflex/plan.key $(RUST_KEPT)/
	@cp target/$(NAME) $(BIN)/hero_reflex.new && mv -f $(BIN)/hero_reflex.new $(BIN)/hero_reflex
	@rm -f $(HOME)/hero/var/sockets/local/hero_reflex/rpc.sock
	@$(BIN)/hero_reflex --start

give-back: ## Put the kept Rust program back, on the rows as they are now
	@test -x $(RUST_KEPT)/hero_reflex
	@$(BIN)/hero_reflex --stop
	@cp -p $(RUST_KEPT)/hero_reflex $(BIN)/hero_reflex.new && mv -f $(BIN)/hero_reflex.new $(BIN)/hero_reflex
	@$(BIN)/hero_reflex --start
