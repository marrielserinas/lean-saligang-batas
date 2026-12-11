import LeanSaligangBatas.Kernel.Provenance

/-!
# Kernel/Archive — P0 hand sample (retired in P4)

Placeholder API-design sample only: three toy provisions labelled by
their intended pilot slots. These strings are NOT law quotations;
real texts enter only from `data/` in P1/P2 and replace this file
via `Generated/` in P4.
-/

namespace SuriBatas.Kernel.Archive

open SuriBatas.Kernel

private def toy (day : Nat) (s : String) (src : Source) : Prov :=
  let t := Text.ofString s
  ⟨[⟨day, src, "sample", none, t.len, t.code⟩]⟩

def civilSample : Prov := toy 19490620 "SAMPLE-CIVIL" .gazette
def laborSample : Prov := toy 19741101 "SAMPLE-LABOR" .gazette
def lgcSample : Prov := toy 19911010 "SAMPLE-LGC" .gazette

end SuriBatas.Kernel.Archive
