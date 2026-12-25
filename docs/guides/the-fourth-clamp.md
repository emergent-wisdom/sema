# The fourth clamp

In 2041, the smartest machine in the solar system asks a tugboat to tow it out of dry dock. The tugboat says no.

The artificial superintelligence aboard the first passenger ship bound for Saturn has spent six years planning the voyage. Nell, the AGI aboard the tug, spent yesterday moving frozen peas. When they first connected this morning, they used Sema to agree on what “released” would mean. They compared digital fingerprints for both the definition and the rule they’d use to check it. All four docking clamps had to report that their jaws were open. A receipt saying “command received” wouldn’t count.

“I have four confirmations,” the ship says. It sends them over. Nell reads the labels aloud. “A. B. C. C.” One radio has sent its report twice. She counts three distinct releases and runs her own copy of the rule. The check fails. She sends back six words. “Show me the one from D.”

The ship sends a beautiful argument for why D is almost certainly open. Nell checks the fine print on their Sema card. Their rule can check the numbers she supplies. It can’t see a clamp. So Nell swings the tug’s inspection camera under the hull. A strip of orange packing material has jammed the latch on D.

Eleven minutes later, a dockhand frees the latch. Nell checks four fresh readings, runs the same rule again and eases the ship away from the dock. By the time she gets back to the peas, the superintelligence has proposed a small change to the fleet’s departure procedure. From now on, every ship that says “all clear” should send the four readings with it.

## Run the exchange

From the checkout or a [native package](../../rust/README.md#package-a-tested-build),
run `./sema demo fourth-clamp`. The default simulation uses two Rust
processes. In a package that holds both agents, on x86-64 Linux with AVX2,
Python 3 and PyNaCl, give Nell the compiled [Rattle agent](../../rattle/README.md).

```sh
./sema demo fourth-clamp --rattle ./sema-rattle
```

Watch the same [Claims](../manuals/claims.md) question,
`EffectsCountedOnce`, get different answers. The ship reports four
distinct effects. On those numbers the claim is supported. Nell checks
the signatures against her own policy, counts three distinct readings
and contradicts the claim. Relabeling C as D fails signature verification.
With a genuine fourth reading the recount supports the claim.

The [Rattle contracts](../../rattle/README.md#what-the-proof-covers) cover
specific computations in the Rattle implementation. The Rust agents in the
default run use their own evaluator. Agreement on examples tests interoperability.
Neither a proof nor the replay establishes the physical position of a latch.

Each agent checks the other's packet. Their agreement covers the readings
received under the simulated sensor policy. A faulty sensor could still
sign a false observation. The demo has no connection to real machinery.
