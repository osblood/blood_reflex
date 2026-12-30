## mycelium

This machine's own node on the encrypted peer-to-peer overlay network. See its overlay address and key, manage the peers it connects to, inspect its routes and traffic counters, send and receive messages to other nodes, decide which topics are accepted and bridge them to local services, use proxies and a gateway to remote services, and test link speed between two nodes.

- node
  - show this machine's overlay address, subnet and public key, and look up which node key owns an overlay address
  - show routed packet counters per source and destination
  - change the node key, listen ports or network interface settings, read its live settings and restart the overlay node
- peer
  - list the peers this node connects to, with their connection state and traffic, and add or remove a peer by endpoint
  - these are the overlay node's own peers; named remote Hero routers are hero_router's mycelium domain
- route
  - show the selected best routes, the fallback routes and the subnets still being looked up on the overlay
- message
  - send a message to another overlay node by address or key on a topic, optionally waiting for its reply
  - take or peek the next incoming message, reply to one, and check the delivery state of a sent message
  - raw node-to-node messaging; messages between Hero routers go through hero_router's messages domain
- topic
  - decide which message topics this node accepts: default accept or deny, the topic allow list, and the sender subnets and keys allowed per topic
  - forward a topic's incoming traffic to a local service, or expose a remote topic as a local endpoint or web proxy
- proxy
  - list the proxy nodes on the overlay, connect to or disconnect from one, and start or stop probing which proxies are reachable
- gateway
  - set the local address of the gateway that sends requests to services on other overlay nodes, add, remove and list its destinations, and show its status
- network
  - list, create and delete host bridges and the addresses on the interfaces the overlay manages
  - show which local addresses the overlay listens on, set that listener policy, and show the network status
- ipperf_server
  - start or stop a speed-test target on this node, see its status and the test sessions it served
- ipperf_client
  - run a speed test against another node's test target, follow its progress or result, stop it, and list past tests
