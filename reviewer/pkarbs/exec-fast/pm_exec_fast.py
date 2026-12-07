"""Polymarket live order path speed-ups for PK cells (Nick card 7 Dec 05:35:25Z "All: X1-X6 plus D1, D2 paper"; audit pkarbs 546f14d0c5
reviewer/pkarbs/PK-EXEC-AUDIT-20261207.md). Execution only: no strategy rule, price, size or time-in-force changes.

X1 pre-load order metadata at connect: one get_clob_market_info per condition fills the clob client's tick size, neg_risk and fee caches
   for both tokens, so the first order on a token does not wait for those GETs (Nautilus 1.231 passes only neg_risk to create_order).
X2 keep the HTTP/2 connection warm: GET /ok every WARM_S seconds (J1 29 Nov: warm RTT p50 48.5 ms vs fresh 61.7 ms).
X3 sign the orders of a batch at the same time instead of one after another (EIP-712 sign ~4.2 ms each on J1).
X4 split batches into chunks of at most MAX_BATCH (Polymarket post_orders takes 1-15 orders; Nautilus 1.231 does not split).

PK is PAPER ONLY (TRADING-AUTHORISATION 7 Dec): nothing here is wired into a running cell. Use FastPolymarketLiveExecClientFactory in place
of PolymarketLiveExecClientFactory only when Nick approves a live PK cell."""
import asyncio

from nautilus_trader.adapters.polymarket.common.symbol import get_polymarket_condition_id
from nautilus_trader.adapters.polymarket.common.constants import POLYMARKET_VENUE
from nautilus_trader.adapters.polymarket.execution import PolymarketExecutionClient
from nautilus_trader.adapters.polymarket.factories import PolymarketLiveExecClientFactory

MAX_BATCH = 15
WARM_S = 15.0
PREWARM_CONCURRENCY = 8


class FastPolymarketExecutionClient(PolymarketExecutionClient):

    # ---- X1 + X2 -------------------------------------------------------------------------------------------------------
    async def _connect(self) -> None:
        await super()._connect()
        await self.prewarm_metadata()
        self._warm_task = asyncio.ensure_future(self._keep_warm())

    async def _disconnect(self) -> None:
        t = getattr(self, '_warm_task', None)
        if t is not None:
            t.cancel()
        await super()._disconnect()

    async def prewarm_metadata(self, instrument_ids=None) -> dict:
        ids = instrument_ids if instrument_ids is not None else [i.id for i in self._cache.instruments(venue=POLYMARKET_VENUE)]
        conds = sorted({get_polymarket_condition_id(i) for i in ids})
        sem, ok, bad = asyncio.Semaphore(PREWARM_CONCURRENCY), [], []

        async def one(c):
            async with sem:
                try:
                    await asyncio.to_thread(self._http_client.get_clob_market_info, c)
                    ok.append(c)
                except Exception as e:         # a miss only means that token pays the lookup on its first order, as before
                    bad.append(c)
                    self._log.warning(f'prewarm {c}: {e!r}')

        await asyncio.gather(*(one(c) for c in conds))
        self._log.info(f'prewarm: {len(ok)}/{len(conds)} markets cached')
        return dict(ok=len(ok), failed=len(bad), markets=len(conds))

    async def _keep_warm(self) -> None:
        while True:
            await asyncio.sleep(WARM_S)
            try:
                await asyncio.to_thread(self._http_client.get_ok)
            except Exception as e:
                self._log.warning(f'keep-warm: {e!r}')

    # ---- X4 ------------------------------------------------------------------------------------------------------------
    async def _submit_valid_orders_batch(self, orders, post_only: bool) -> None:
        if len(orders) <= MAX_BATCH:
            return await super()._submit_valid_orders_batch(orders, post_only=post_only)
        chunks = [orders[k:k + MAX_BATCH] for k in range(0, len(orders), MAX_BATCH)]
        await asyncio.gather(*(super(FastPolymarketExecutionClient, self)._submit_valid_orders_batch(c, post_only=post_only) for c in chunks))

    # ---- X3 ------------------------------------------------------------------------------------------------------------
    async def _sign_orders_for_batch(self, orders):
        """Same result as Nautilus 1.231 (order kept, failures rejected and left out), but every order is signed at the same time."""
        if len(orders) <= 1:
            return await super()._sign_orders_for_batch(orders)
        res = await asyncio.gather(*(super(FastPolymarketExecutionClient, self)._sign_orders_for_batch([o]) for o in orders))
        signed, args, vids = [], [], []
        for s, a, v in res:
            signed += s; args += a; vids += v
        return signed, args, vids


class FastPolymarketLiveExecClientFactory(PolymarketLiveExecClientFactory):
    @staticmethod
    def create(loop, name, config, msgbus, cache, clock):
        client = PolymarketLiveExecClientFactory.create(loop=loop, name=name, config=config, msgbus=msgbus, cache=cache, clock=clock)
        client.__class__ = FastPolymarketExecutionClient
        return client
