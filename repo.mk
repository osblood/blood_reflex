# blood_reflex: the contract is that of hero_reflex, the service has a name of its own
# The program is hreflex (server/): the server and the command line. The service keeps the name blood_reflex.
NAME     = hreflex
CONTRACT = hero_reflex

##@ blood_reflex
.PHONY: contract
contract: ## Copy the contract again from ../hero_reflex. Commit it by itself
	@rsync -a --delete --exclude=/oschema ../hero_reflex/services/hero_reflex/ services/hero_reflex/
	@git status --short services
