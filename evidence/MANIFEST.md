# `evidence/MANIFEST.md` — the 156 files this migration MOVED, each with its size and sha256

*Not the landed set. 163 files land; this manifest lists the 156 that were moved in,
and the seven it excludes are named in the next section. The title said "the landed
set" until the sweep section below was refused three times for the same conflation
and the rule was applied to the line every reader sees first.*

Staged 2026-09-05 under the founder's **ruling 3 of 2026-09-05**. Source directory:
`/Users/deepankerseth/Work/libration-campaign` (216 files, 4,407,587 bytes, excluding
`build/` and `.DS_Store`). This manifest is what makes the set auditable later.

## The set, in one line

**156 files, 3,176,619 bytes.** *Definition of the count: every file staged under*
*`evidence/` except the seven this migration authored — the five `README.md` files,*
*this manifest, and `manifest.tsv`. Those seven document the set; they are not the set.*
The staged tree therefore holds 163 files in total.

## Verifying the set has not drifted

```sh
cd evidence && awk -F'\t' '{print $1 "  " $3}' manifest.tsv | shasum -a 256 -c -
```
All 156 rows verified OK at staging time. `manifest.tsv` is
`sha256<TAB>bytes<TAB>path`, sorted by path under the shell's default locale — which
is what a reader running `sort` gets, and is not the order `LC_ALL=C sort` produces.

## Counts, each with its definition

| group | files | bytes | definition |
|---|---:|---:|---|
| Root — the campaign's standing references | 4 | 42,291 | files at `evidence/` root that are evidence, not documentation of it |
| `captures/` — gate transcripts and CI receipts | 50 | 2,264,119 | 43 `land-capture-*.txt` — **42 runs and one mid-run snapshot named as such** — plus 6 `gh` check readouts and `README-captures.md`. Not one file per run in either direction: one run's capture was lost to a wiped scratchpad and is not here |
| `doors/` — independent verifications | 14 | 487,625 | one file per door run |
| `briefs/` — dispatch prompts and landing windows | 46 | 217,922 | one file per agent brief or staging script |
| `landings/2026-09-03/` — paperwork as drafted at that sitting | 36 | 133,998 | one file per banner or commit message drafted 2026-09-03 |
| `landings/2026-09-05/` — paperwork of the 2026-09-05 landings | 6 | 30,664 | one file per banner or commit message used 2026-09-05 |
| **total** | **156** | **3,176,619** | the sum of the six rows above |

Split check: 4 + 50 + 14 + 46 + 36 + 6 = 156.

## Every file

### Root — the campaign's standing references — 4 files, 42,291 bytes

| bytes | sha256 | path |
|---:|---|---|
| 2,102 | `3086bae2506a4bfa7fd20f2426dff259df53656fb56cff87bb29035f048448a6` | `BOOT_PROMPT.txt` |
| 17,211 | `52098c1410b23972cabff3d82d2b58f4678b1474799059cb3526c5755148c426` | `CODEX_FACTS.md` |
| 21,832 | `25794cfb603b7ab86c098367ff12903b9ebeeaa78ebf3513c8ed3d39ad695097` | `CODEX_HELP_VERBATIM.txt` |
| 1,146 | `dcf12e7d3b5643dc9ada59b87a74705b420382da24464a93d1d2dc5375b267cf` | `NEXT_FREE.md` |

### `captures/` — gate transcripts and CI receipts — 50 files, 2,264,119 bytes

| bytes | sha256 | path |
|---:|---|---|
| 2,292 | `1479712c362cf422044fd1d6e20da807bb10faab91f1f3ca4432813db67ebeca` | `captures/README-captures.md` |
| 324 | `8ddb6865cf4e6888946a983912954429402f767df2a257e83cd1bee4e4cdc87e` | `captures/ci-raw-115.txt` |
| 324 | `8ddb6865cf4e6888946a983912954429402f767df2a257e83cd1bee4e4cdc87e` | `captures/ci-raw-116.txt` |
| 324 | `8ddb6865cf4e6888946a983912954429402f767df2a257e83cd1bee4e4cdc87e` | `captures/ci-raw-117.txt` |
| 324 | `8ddb6865cf4e6888946a983912954429402f767df2a257e83cd1bee4e4cdc87e` | `captures/ci-raw-118.txt` |
| 18,595 | `80b809de215eaf47fd4eea39185969ee3c674dbee80ad1df7a069c846acf68e0` | `captures/ci-watch-115.txt` |
| 8,345 | `0b7c8befdf8b4b0562f612bd3b52513bdccd926a67de82e125aa6d28e997634f` | `captures/ci-watch-116.txt` |
| 52,012 | `5dfcf7145f2fcbe214603f079941ac29de5a38dc301efb3484c2b5613a9d34d6` | `captures/land-capture-arc1-ledger.txt` |
| 52,344 | `9ec16095d6f21b62dcd73a528352dcfa2702664cf7f3871d7405cf8bd2293352` | `captures/land-capture-arc1.txt` |
| 52,117 | `2541b49137aeccbda9e352ce495c3ee9ea0c499c20f31da1559916714d9bcd51` | `captures/land-capture-arc2-ledger-retry.txt` |
| 48,477 | `00d06a57f0cd0696c288a7dbd7b7827e476cf4ac1ab6da34558bf46384a1accf` | `captures/land-capture-arc2-ledger.txt` |
| 52,337 | `ff2a40c2d2709a07fc65f1eb6af7ba8e76ee2b2aa635e2ee8aa41125d5564c85` | `captures/land-capture-arc2.txt` |
| 52,178 | `8861b0dfc2f9eb5556c05536c507b91105b34eda4945539154e01fa07895d846` | `captures/land-capture-arc3-ledger-retry.txt` |
| 48,525 | `4fa932ebaeddd885e5dcae3ef1432313a2a34f4b9cf87a9773eae93c7bb2d940` | `captures/land-capture-arc3-ledger.txt` |
| 52,378 | `419eedd2b699b4293a2d8d548e98c3579d87612b4cdbc2a0546849e11b5d1c69` | `captures/land-capture-arc3.txt` |
| 52,176 | `64afeab55bbb66ce73dfdfac85f3e1d2230420333bc5f74957186c0f63fbde70` | `captures/land-capture-arc3b-ledger.txt` |
| 52,309 | `915cdc353d4c62c36177d31d464c8b7596b624ff46d1d97bb80ce2cb8cb1eae7` | `captures/land-capture-arc3b.txt` |
| 52,088 | `95444e2ed5ec9e56aa620984892ec1cd92d782611d178e8ffdff0584c8a5c3db` | `captures/land-capture-arc4a-ledger.txt` |
| 52,576 | `aafebf4afa5c6626416febf330496b8db54378b35a828b6abdc08b8314cf36a1` | `captures/land-capture-arc4a.txt` |
| 52,184 | `b717da56fbd284cb105f3752c5062f7d9774659d4c2d782994477610fb762421` | `captures/land-capture-arc5-ledger-retry.txt` |
| 48,525 | `62b9bffb89f7460f0a7896506c874ab62fa15f0f75eedb0634998be40e036c92` | `captures/land-capture-arc5-ledger.txt` |
| 52,282 | `b637513e6c89ab3623a325618bae56d95a99ce3aa1e7798b538acf25620f5749` | `captures/land-capture-arc5.txt` |
| 52,353 | `cd38aeff5569cf6147aa657946d4a2e096a56ebf294d3c67865ab09ba52ea1e1` | `captures/land-capture-arc5b-ledger-3.txt` |
| 52,352 | `557c6f57ffa38c8a31df4d9e4d89da220d09571f0a826f02aec7b5f356a19366` | `captures/land-capture-arc5b-ledger.txt` |
| 52,335 | `65a6b80a544b142f09c2e50dc3e2ec9b24eda3a398dfe5e1ce5e03996e8c3498` | `captures/land-capture-arc5b-retry.txt` |
| 48,549 | `4c17ddbee50840acb6916590200789107a95652f7716ca08d0d7f18d2f1dda47` | `captures/land-capture-arc5b.txt` |
| 52,690 | `a2de3a9c67ab9990c187d0807cb69d168c572c89003a91d12e07ea8bc9c345db` | `captures/land-capture-drafts-2.txt` |
| 52,695 | `2f27cf94007a4d2e0c9065663115e28eb011c8915d5816e7f3d9df80b076e22e` | `captures/land-capture-drafts-3.txt` |
| 52,702 | `3fb0583dde7668c8f50634605d59f3313d6f4b56e967920f87ae00831b5a58f0` | `captures/land-capture-drafts-4.txt` |
| 52,697 | `c5dd3dbb45bd3c7f61f4d05ff9373c99d19a5ffb90dec9fe2e163d2a77e8a550` | `captures/land-capture-drafts.txt` |
| 52,348 | `25f42714aa0161f0cce7e394453194edeafacced7b53f04fbe5bccba539a0712` | `captures/land-capture-freeze-2.txt` |
| 48,559 | `91d9c174792bacde9c7f3af8213d1cd6763019d0a0a71cb653d2ea37d0cdd2df` | `captures/land-capture-freeze-hardening-2.txt` |
| 52,458 | `0575493f8a720f003ab17fb80fca1be2feff2dc221f8b1426f676fe0d33c0902` | `captures/land-capture-freeze-hardening-3.txt` |
| 52,455 | `6629236acae5d98125d3c9088b724693bf3e0314a6734d84a3079a8492a5e266` | `captures/land-capture-freeze-hardening-4.txt` |
| 52,463 | `9858e702323b5fe9cb544597bcde99077370cfe342fb141b41153f3720739416` | `captures/land-capture-freeze-hardening.txt` |
| 48,554 | `808cc1e1e7d1b4b2004efc13491e5920cd0923992fc73419aac794afadbb3bc0` | `captures/land-capture-freeze-remainder.TRUNCATED-SNAPSHOT.txt` |
| 52,343 | `d496f9ae571d7f41526eeb7920e82ec0bb85a858ee734469482ff8ce64e8e13c` | `captures/land-capture-freeze.txt` |
| 52,391 | `fa58cfc2aa050c1473aa9b6006744a689735274231ccc7dcd0812ef9470c0764` | `captures/land-capture-handoff-cure-2.txt` |
| 52,401 | `d6d8620b38799b52cf9bdc0dfe00aa18f3a31c33f2c39076460b7a0db68a770f` | `captures/land-capture-handoff-cure.txt` |
| 52,547 | `96b968922a23ecdc04954e2016bc43519a59345f8ced4301132bf5b7fc732ec5` | `captures/land-capture-handoff.txt` |
| 57,310 | `91e04d2539670374a469948be6478b14aab3999b64d131bde712a6753ec5b168` | `captures/land-capture-letter-records-2.txt` |
| 56,717 | `bb5a0e9b340d714b343fb9b83b65b02f29cf078fc017a8ad16f7846531e3bb52` | `captures/land-capture-letter-records.txt` |
| 52,233 | `44fda1c69ec86658d20a0807484f30782f71fb3ef9cf65edb26dc178b2263ae7` | `captures/land-capture-manifest-rows-2.txt` |
| 48,517 | `501548b7d35f2e2b5c0d12ec7469a905b33a67a323f088d3b3b0c2dc7a61103c` | `captures/land-capture-manifest-rows-3.txt` |
| 52,235 | `7ddfdf0dfce8eacdac950f8338735cc480abba8655796dddbc6baf37509ecbdc` | `captures/land-capture-manifest-rows-4.txt` |
| 52,238 | `6feac6a11a0792e2c9cb17141f53cc2e1d01d8cbcf686443028851e196239efb` | `captures/land-capture-manifest-rows-5.txt` |
| 52,243 | `65c5940e00df7ab6b0b0cfbd401aa285293328ca6a87ccb2517079a268c260f8` | `captures/land-capture-manifest-rows-6.txt` |
| 52,232 | `a653e2815f9385fd1f140b90ee77077993b2888506dc83ea7ef0f292fb98758f` | `captures/land-capture-manifest-rows-7.txt` |
| 52,227 | `f959d95cab6285a677ae29628e2614343172fe7a209645b5fde1bd87f9e5c6bb` | `captures/land-capture-manifest-rows.txt` |
| 52,239 | `f6a0b53c43978febd9dc9c96d5cf68c1019c801132cb32127e18dfee8549e46a` | `captures/land-capture-ruling2.txt` |

### `doors/` — independent verifications — 14 files, 487,625 bytes

| bytes | sha256 | path |
|---:|---|---|
| 56,147 | `8a96f8ac8cbd9e919030cdf5538dcc8be2c999fe5a93cfc7d5e38cc8128fa40b` | `doors/banner-door-handoff-cure.md` |
| 79,292 | `f393d524d9d3fa2c01dd7e107f864387a44c72822eb623b655110ca45dfc22f2` | `doors/banner-door-handoff.md` |
| 54,799 | `07420e40bbaee6b7067b6969db694dcc8c058afda234680f01d03ada828e246d` | `doors/banner-door-letter-records.md` |
| 49,562 | `223b7a1696bc90d183e7568b1d8deddfadd311a12e45a48c5d1dc2e20790f82b` | `doors/cold-exam-run1.md` |
| 50,170 | `99d7f6c143a17a4c2d8802d1612bc21e03d6de64d25a20a604b4747e463a6e08` | `doors/cold-exam-run2.md` |
| 22,569 | `a6500a64aaecdf02404a9b0e92544b81c40af8ac32e21a47dd349ec263b27330` | `doors/door-manifest-rows-report.md` |
| 21,132 | `359d279a03681a09649ead446887b777995fa4e869f2b029ee2a4c70d347d92c` | `doors/freeze-remainder-banner-door-report.md` |
| 17,432 | `cda78eda9710d4e370d031484c350fe71c427fa9da960e5ec06ff984b9b49159` | `doors/freeze-remainder-door-report-round2.md` |
| 22,234 | `c9374c9693c07d1bd89d53073e36fd53fb52c03af7a4a005380e3f429303aaed` | `doors/freeze-remainder-door-report.md` |
| 12,661 | `8108a8c1c8bb28fb6c0394941ee8fdace2c9cf2f6a9c23589e5ef91902292d86` | `doors/freeze-remainder-records-door-114.md` |
| 24,192 | `85651c149de3bc7f2223bd1fb8c6b0fe9c5994c35782122abfaaf1818aee7c24` | `doors/records-door-115.md` |
| 25,354 | `b54be56385ee09b7f67e3462f8a194e58665529e2772cf57d71541ec1aa8a928` | `doors/records-door-116.md` |
| 26,896 | `be304564121589e9370fb24dbfc3a07106d23c17072f4f3f32c92baf8edacb06` | `doors/records-door-117.md` |
| 25,185 | `760ca9d1bf23c42ee55f9e25cedfe3a23e2ce3cf5916d650cfdfae6aa59021c0` | `doors/records-door-118.md` |

### `briefs/` — dispatch prompts and landing windows — 46 files, 217,922 bytes

| bytes | sha256 | path |
|---:|---|---|
| 5,750 | `bcfe14f125c1f681ed89a5b2a9d05916511d9f614b93df92292f97b19ec595c2` | `briefs/arc-d03-dispatch-prompt.md` |
| 3,740 | `ce956948f3ceb8561beb831e6c4a2ab0427f1049fb9d17334c6e5e2fbebc9e0f` | `briefs/arc-d04-dispatch-prompt.md` |
| 3,795 | `e5e51e892e49a298d91069f949db2273313858bdd0d2797d78678c669d2fbe7c` | `briefs/arc-d06-dispatch-prompt.md` |
| 4,659 | `bbe75180fdc2d13050d218338ec6a667679c38d06b20c13ad093053890b3983d` | `briefs/arc-d09-dispatch-prompt.md` |
| 4,121 | `e1ebcb702f55f21726cf96e4128e90c037dc726a77454d99c8cfda59472eb93c` | `briefs/arc-f007a-dispatch-prompt.md` |
| 3,919 | `30de81ff337465dacc0c924214b48c3136800b6fd076ff5c00e555e86bd83f4b` | `briefs/arc-f008a-dispatch-prompt.md` |
| 7,852 | `768cde4711c92d5f9bfaf852d87483e50126754c3a0a7aebae1c2afad2055835` | `briefs/arc-f010a-dispatch-prompt.md` |
| 3,649 | `71f923e4e1730c4bd4aa9ff0e80b4385612bf7dbd3043cf1aad0668603b6b829` | `briefs/arc-f011a-dispatch-prompt.md` |
| 6,566 | `5fcfb57202af3b0549c1862bfbceb5a5c185a48b180ff85ceb96b59bc54a3b34` | `briefs/arc-freeze-dispatch-prompt.md` |
| 6,640 | `86bd29a4ead551319b5aa0f0862427a3ed5f2c6d46a627cdc2a7878ef6358cea` | `briefs/arc-freeze-hardening-dispatch-prompt.md` |
| 5,552 | `2676698bd7ef5f6e575eed2a796f8c088adb2762df18e1202c9a0f3f3be02481` | `briefs/arc-ruling2-dispatch-prompt.md` |
| 5,292 | `dbc9dbe68a4e2c20bde206eb1bc374e9bfaf07efa5466fa67c65bfdbf03ba3fb` | `briefs/door-3b-records-prompt.md` |
| 6,032 | `f8e7d4ab5b1e8c08e39849f45b168577434fc228fbda5c9f3d08d542e9e68bdd` | `briefs/door-4a-records-prompt.md` |
| 4,921 | `8291d4d1741c614582830d732f0c1ed180c0859ca42f8dace69b7fe6bdd56863` | `briefs/door-arc3-ledger-prompt.md` |
| 4,665 | `7f52ddf712d51ba4a1f0854b79570d7708442e74eb6374e2da76edb9d47f1d60` | `briefs/door-arc3b-prompt.md` |
| 10,103 | `97db8d7f9379e56ddd20d72d2a9ec9b3e757a8b598d56245c9ef6587724afc77` | `briefs/door-arc4a-prompt.md` |
| 7,529 | `5e486578824ff79a33bdd2820e144e1d18d4cbc23b79384b148cb97c4b34610d` | `briefs/door-arc5-prompt.md` |
| 6,843 | `41afc68c51d2f107f641d3734f81a9c2a8e2f14a21fcf630e8001c61486fd4fd` | `briefs/door-arc5-records-prompt.md` |
| 6,177 | `704e9425da6446278a7b75820a403d5afebda8115b96c69e2ecb8aa992446539` | `briefs/door-arc5b-prompt.md` |
| 7,020 | `f247cea441a823568b04009edf225ea065577cca369970b03224a53f9b40d3b4` | `briefs/door-arc5b-records-prompt.md` |
| 3,835 | `10b277826062d0c1558198bae83b66c4a655a34ee15526870966bb320ebe2d95` | `briefs/door-d03-prompt.md` |
| 4,161 | `d1787fe3a6378c6f9256ea26e99f7219b98bf53f0ec6d6dd6c121cb77e1986e5` | `briefs/door-drafts-records-prompt.md` |
| 5,876 | `20ae7a653cb2fd6ad5681ddf52e80909c5088ac642037581dbce5b3d3bafa904` | `briefs/door-f010a-prompt.md` |
| 4,879 | `2ef7592538ac32c823f6b99763daa1b73eab5637de4dda96d5d5e9875854d6af` | `briefs/door-freeze-hardening-prompt.md` |
| 4,926 | `c6c6b3ab02afd15f128e8d922c3662d7b13ec27c17a194da97ffa332454483f3` | `briefs/door-freeze-prompt.md` |
| 8,368 | `2c1e7d6c6d12597d7317acdd2df25a891ed1f34c21e1e129b4443960177d0167` | `briefs/door-records-3-prompt.md` |
| 4,375 | `ce06eb9b1145acab35f58b83ee03e04a5822c0ed798f3aa3d952da9e3009e2ac` | `briefs/door-ruling2-prompt.md` |
| 4,342 | `af4332b87d6f5223d5696d9bbd471d50fa540fb932e58c687259fdb59d638d38` | `briefs/drive_d02_claims.py` |
| 2,538 | `9526bf0905c7f40fa94679056608eef0532d4472bbe86b65c64bf745e8978f0f` | `briefs/free-tree-window-3b.sh` |
| 3,274 | `606a7b7b144a892fb1030ee29534be7e2a24a60fbfe36789ead4ccdc43209cbb` | `briefs/free-tree-window-4a.sh` |
| 3,300 | `c90fb5fe05076f276a4464dac3c073e51527c906a7bb6332a12eccfa6d24a311` | `briefs/free-tree-window-arc5.sh` |
| 4,865 | `77080dbaa6ef2b8637060fa52d9b19cc40c5f641772d93aefaa9d4d244f5d176` | `briefs/free-tree-window-arc5b.sh` |
| 2,517 | `a02c7d909c02c2053e96f888af260cc6af95fed4b81ccd817add76b0699c98f8` | `briefs/free-tree-window-drafts.sh` |
| 2,854 | `b7b8bbfbebbda8d6bcdda5cd8f4cb391214d51bafc306706995ee3072d33573f` | `briefs/free-tree-window-freeze-hardening.sh` |
| 3,272 | `c5fa95acbf0ff8cefce1346f077ea89b188df0612610bf59495f0f20139683dd` | `briefs/free-tree-window-freeze-remainder.sh` |
| 3,316 | `a3a5f3d7393b52eabf5e7907162432eb7899b22f1d9aa2e67563d66d67fe3a92` | `briefs/free-tree-window-freeze.sh` |
| 2,521 | `339f0c11cebbac203efe5b126c0684f14f2910e57e9156657e8e18f52986d1e4` | `briefs/free-tree-window-handoff-cure.sh` |
| 2,512 | `362973e2ac17638c055ce6a9fb7147473e46e6a3bb7ca7d0ee8e2c90649715c1` | `briefs/free-tree-window-handoff.sh` |
| 3,426 | `c466e6e897c46d066354df05362107e48959da10e5c5dc9fbae0d947d910e1ca` | `briefs/free-tree-window-letter-records.sh` |
| 2,259 | `cd99aee0b543b712586d2a3f63d15d7f7ac79a7c92522d40ec28a9e10167ef03` | `briefs/free-tree-window-manifest-rows.sh` |
| 2,483 | `a47020957a44ea93648dc162f2c048032310d60ae4fab9f4b8143c85090e08fd` | `briefs/free-tree-window-ruling2.sh` |
| 2,087 | `85b9ae1a7a865a1b9a01d185246a930c0af98613d1a530d76942dff4f5d1c19a` | `briefs/window-3b-records-edits.py` |
| 1,996 | `bccfaf6ef4ff2e6c22b84a7c4c0c50b531919609c0e5a8525373672603a29099` | `briefs/window-4a-records-edits.py` |
| 3,038 | `c085dfd065455b3145db4817f6870c541b516973f53490ac0a60a5b20dde4420` | `briefs/window-arc5-records-edits.py` |
| 13,335 | `a1390f482b82374a6c9d2bc8fdb110c982d8a0593aced319a6b0338baac598ef` | `briefs/window-arc5b-records-edits.py` |
| 2,742 | `7d51733bbc14e10869dd5a76c4e7e0b152cac58b3167a5235b4e182483f91bc3` | `briefs/window-manifest-rows.py` |

### `landings/2026-09-03/` — paperwork as drafted at that sitting — 36 files, 133,998 bytes

| bytes | sha256 | path |
|---:|---|---|
| 1,914 | `17095d357080d59f06cdbeb3528191dceb82467cb825180465d542c3714372f3` | `landings/2026-09-03/banner-arc1.md` |
| 2,678 | `ea36b70bdab8e24b5c3839b83e66fc24a6d77542cf00b730226870cc716eb520` | `landings/2026-09-03/banner-arc2.md` |
| 4,454 | `4f41fca7d96cbeaf5012c684aa43b8c5cf67caefcdfb1a8840f72b9d4e109232` | `landings/2026-09-03/banner-arc3.md` |
| 4,808 | `b5d9b54678fbc9ca275274931ec947a611d01919c4f39761ba5710ef9fbd0c0c` | `landings/2026-09-03/banner-arc3b.md` |
| 8,257 | `5b4f804f07d8caa71e30baedb76cc8ff4220c81f5a44e38668b3eb1c8cd28b9b` | `landings/2026-09-03/banner-arc4a.md` |
| 6,930 | `b4f707cc79cb7308de7239419b78cc58ddeade757f262a6dbb14a36f97b9e172` | `landings/2026-09-03/banner-arc5.md` |
| 8,524 | `11222023cfa2e5a4169047b7f1ff7a5b71ebd5320030fe330166c53772494804` | `landings/2026-09-03/banner-arc5b.md` |
| 4,175 | `56e8c96925dd90de405a368f6ecce476fa308420491605348151ce8230b89c20` | `landings/2026-09-03/banner-drafts.md` |
| 8,474 | `d24e43a58533b3e5ae1eb212ddf28b9b8366d50deb377a32242746c084692e75` | `landings/2026-09-03/banner-freeze-hardening.txt` |
| 8,640 | `82c1fb352f39a604c708ce786e3287ac93ef17e65681361527e4fcc25bbd9f0d` | `landings/2026-09-03/banner-freeze-remainder.txt` |
| 5,072 | `9fb3ebf0cc453cdade23de5a9f92ae4ad7956f266d17363a110d75ba1f21934e` | `landings/2026-09-03/banner-freeze.txt` |
| 5,466 | `2c957458d6076054f0012c98f2717c8bb031fa3bcd749782c40a438d14bffd77` | `landings/2026-09-03/banner-letter-records.txt` |
| 3,518 | `499df32afa2afb99128756dd4e6238f1e99f41ad7ad35609d10aa1c1df1a4b61` | `landings/2026-09-03/banner-manifest-rows.txt` |
| 3,713 | `ba5ad761a2db52e9e2cb5711c4c5e09fcbc7720f287112896a56c168d1754652` | `landings/2026-09-03/banner-ruling2.txt` |
| 5,825 | `2b3c9e25dd02e19b57a95b89b3e6c1005a1a43f9518f240e52909cfc79e8a507` | `landings/2026-09-03/banner-rulings.md` |
| 559 | `050bc01fbd011077c8438f29b5480977325de284fce8a4592eed19fc01b43406` | `landings/2026-09-03/land-msg-arc1-ledger.txt` |
| 2,751 | `7004aebb379a43693fa22fdf26a4dc6169192424bbcc99b8a7e41ab133a53b5c` | `landings/2026-09-03/land-msg-arc1.txt` |
| 616 | `6695b3ffcd561a1fff9e8ad9e5208eb0d848af48b8f2aa15390fc34ff9f03a5d` | `landings/2026-09-03/land-msg-arc2-ledger.txt` |
| 2,656 | `6e8423e1b54d22bd0535d27fca331bb4b45b661dbdaa8ffadd23253a07dbd15f` | `landings/2026-09-03/land-msg-arc2.txt` |
| 1,009 | `485ee79ffe1ce69ace3df2f8c4f40f0afc3a8025f62c2b063ccc98094595b7de` | `landings/2026-09-03/land-msg-arc3-ledger.txt` |
| 2,724 | `dc1e13daada95bee88a3a7ad096867eb7c314cd6507090e4e17bc0532bc7bfd2` | `landings/2026-09-03/land-msg-arc3.txt` |
| 2,174 | `83c53620b129b53fd174a784986ff5e82c2ac1ff4643d16b2692b5d84a55f711` | `landings/2026-09-03/land-msg-arc3b-ledger.txt` |
| 2,385 | `e5a8199129cf62f21dc9dd13d110b59db574a81da6b57946c284f7974afe94de` | `landings/2026-09-03/land-msg-arc3b.txt` |
| 1,342 | `fd0ea6ac982bb1cf7567c3fc035d1100d5c88b6ab763f9d858f1473ca29ef237` | `landings/2026-09-03/land-msg-arc4a-ledger.txt` |
| 5,038 | `665aa9f685bd6b8bfe62d02b57fa4f4781f2eb69661b7e9423be272803c53ed2` | `landings/2026-09-03/land-msg-arc4a.txt` |
| 1,415 | `cb3d1ea796376b9dc667e701628d54d18d0be492a8490df54c511806e762cfb8` | `landings/2026-09-03/land-msg-arc5-ledger.txt` |
| 5,318 | `0544ff385ce8094ecb2fe13f5ad8fc95228ca21792c7c2f7716c03adae331f2e` | `landings/2026-09-03/land-msg-arc5.txt` |
| 2,068 | `6a1ef6b43e01d3bed2a84ffbc2e8390cd7aa9694f1e2b6fe1280605e138169a2` | `landings/2026-09-03/land-msg-arc5b-ledger.txt` |
| 5,517 | `2811aafda9dfe261a583bff5d61850d58736ff3f37e5bd4f4a0d1f5852a75c6b` | `landings/2026-09-03/land-msg-arc5b.txt` |
| 1,898 | `0cf2bb4f07926076f3e5a74185851e5b6107a70b4f3b5f94c3e808bc19ba163b` | `landings/2026-09-03/land-msg-drafts-ledger.txt` |
| 3,128 | `2f504c87b6e0a88dd55be737e857c8d7aa65303a5ee853d3902d1ae38e3c0cc3` | `landings/2026-09-03/land-msg-freeze-hardening.txt` |
| 3,368 | `dacb468d1970500cbbcd3e403702e1cfb26faf6f7b848828a4631bff6558912c` | `landings/2026-09-03/land-msg-freeze-remainder.txt` |
| 2,083 | `05b58f9ff36e19ea77bff56021f8cc93e6c0a7153e0602a1f3c4709ba7359088` | `landings/2026-09-03/land-msg-freeze.txt` |
| 1,871 | `93f95e43ab4a623096da40b5fb0383c4e624cb4a73923debfd01aa4d6e3aa730` | `landings/2026-09-03/land-msg-letter-records.txt` |
| 1,972 | `b4235e46487bd1358acc997a3a96b9da5d2e030a812c49c6452733e3df31e193` | `landings/2026-09-03/land-msg-manifest-rows.txt` |
| 1,658 | `621500b75371443a30447e99c0bf2ed90d954d5b45dd6c03f806fdc684bda52e` | `landings/2026-09-03/land-msg-ruling2.txt` |

### `landings/2026-09-05/` — paperwork of the 2026-09-05 landings — 6 files, 30,664 bytes

| bytes | sha256 | path |
|---:|---|---|
| 5,528 | `442f78c583121aa74dd4509ccc790f858a2160112318858c84900f33b70a629b` | `landings/2026-09-05/banner-handoff-cure.txt` |
| 8,933 | `f600fcb8083e5eb4fbed990382c473ed379d2c469ab5f6700cf4a6a926fac181` | `landings/2026-09-05/banner-handoff.txt` |
| 7,848 | `7a2a4f131fc39d8abfcb774a6b9c9209224e6f0373053c85dc13e9a0e29c24c6` | `landings/2026-09-05/banner-letter-records.txt` |
| 2,898 | `d2469877f43b3e937642c75914c83a609763a4794ab31cfcb42dc3b1675407d3` | `landings/2026-09-05/land-msg-handoff-cure.txt` |
| 2,867 | `bf848a44f8d3c21f381300a575961450afe3791a127d9eb43c6c9729dce930ef` | `landings/2026-09-05/land-msg-handoff.txt` |
| 2,590 | `e398b9f0a38ff2679b9fa2772694b8385e4d4ccb64d9c248dbacabeb488b8808` | `landings/2026-09-05/land-msg-letter-records.txt` |
---

## What was NOT landed, and why

The source directory holds **216** files (excluding `build/` and `.DS_Store`).
**156** landed. **60** did not. Every one is accounted for below.

**60 = 44 + 13 + 1 + 1 + 1.**

### 44 — SKIP-ALREADY-IN-REPO: byte-identical to a file `git ls-files` already carries

Established by hashing all 216 source files and all 692 tracked files with
`shasum -a 256` and joining on the hash. Not by name, not by eye.

**12 at the source root**, each already tracked under `exchange/` or `crucible/`
(the source copy sometimes carries a different filename; the bytes are identical):

| source | already tracked as |
|---|---|
| `THE_HANDOFF.md` | `exchange/THE_HANDOFF.md` |
| `CODEX_BOOT.md` | `exchange/CODEX_BOOT.md` |
| `check_handoff.py` | `exchange/check_handoff.py` |
| `program-2026-09-02.md` | `exchange/PROGRAM_2026-09-02.md` |
| `rulings-2026-09-02.md` | `exchange/RULINGS_2026-09-02.md` |
| `rulings-2026-09-03.md` | `exchange/RULINGS_2026-09-03.md` |
| `AUTONOMY_BY_PRESENCE_2026-09-03.md` | `exchange/AUTONOMY_BY_PRESENCE_2026-09-03.md` |
| `D1_EVIDENCE_2026-09-03.md` | `exchange/D1_EVIDENCE_2026-09-03.md` |
| `HONESTY_AT_THE_FRONTIER_2026-09-03.md` | `exchange/HONESTY_AT_THE_FRONTIER_2026-09-03.md` |
| `LETTER_FORKS_2026-09-03.md` | `exchange/LETTER_FORKS_2026-09-03.md` |
| `THE_WORST_CASE_CORPUS_2026-09-03.md` | `exchange/THE_WORST_CASE_CORPUS_2026-09-03.md` |
| `founders-letter-answers-2026-09-03.md` | `exchange/letter-drafts-2026-09-03/founders-letter-answers-2026-09-03.md` |

**32 under `records-2026-09-03/staging/`** — the whole subtree. It is the
pre-landing staging copy of the records landing of 2026-09-03, and **every one of
its 32 files is byte-identical to the tracked file it staged**: 1 under
`crucible/`, 6 at `exchange/` top level, 8 under `exchange/letter-drafts-2026-09-03/`,
12 `wc_*.json` and 5 `_tools/` files under `exchange/worst-case-cases-2026-09-03/`.
**1 + 6 + 8 + 12 + 5 = 32.** Re-landing it would put a second copy of 32 tracked
files in the repository under a path that says "staging".

### 13 — SKIP-SUPERSEDED: `handoff-sections/`

`cat handoff-sections/*.md` reproduces `THE_HANDOFF.md` **byte-for-byte** —
sha256 `6a7d5f49220b76d628df2934b54895540c915f230e4910debe3414bba002f6c2`,
which is also the sha256 of the tracked `exchange/THE_HANDOFF.md`. The thirteen
sections carry **zero** bytes not already in the repository. Landing them would
put a second, silently-driftable copy of an 87,830-byte tracked document beside
the original.

The decomposition is recorded here rather than kept, so nothing is lost: the
boundaries are the `---` horizontal rules that open sections `01a`, `02`–`11`,
plus one boundary that is not a rule — `01b` begins at the line
`### 1.4 The docket, in his order`. Nothing in the repository references
`handoff-sections/`; the one reference anywhere is in
`doors/banner-door-letter-records.md`, which lands.

### 1 — SKIP-SUPERSEDED: `THE_FOUNDERS_LETTER_draft_2026-09-03.md`

215 lines, 23,825 bytes. The tracked `crucible/THE_FOUNDERS_LETTER.md` is the same
215 lines, 24,070 bytes, differing in **two lines — 3 and 215** — and the byte
arithmetic closes exactly: line 3 grows 704 → 802 and line 215 grows 350 → 497, and
98 + 147 = 245 = 24,070 − 23,825. **Line 3 is the tense**: the draft's preamble says
the interview is open where the landed one says it closed on his word. **Line 215 is
not.** The draft ends *"Nothing in this file was edited after his word."* The landed
file narrows that to *"No question and no answer in this file was edited after his
word; the preamble above alone was re-tensed, as this file entered the book, to
record that word — and this note narrowed to say so."* So the draft's unique content
is **an unqualified assertion the landed file deliberately retracted**, and the
landed file does not carry everything the draft carries: it carries a narrowed
replacement. *(Refused by the records door of pull request #122, which read the two
lines. Three earlier doors passed this section; one of them rebuilt the whole
44/15/1 accounting by hashing, and hashing proves non-identity without counting
lines.)*

### 1 — duplicate within this set: `briefs/door-manifest-rows-report.md`

A *door report* misfiled among the briefs. Byte-identical (sha256 `a6500a64…`) to
`doors/door-manifest-rows-report.md`, which lands. The content lands once, under
`doors/`, where its kind belongs.

### 1 — SKIP-SUPERSEDED: the earlier `briefs/free-tree-window-letter-records.sh`

The source held two files of this name with different content. The one under
`briefs/` (3,328 bytes) sets `S="/private/tmp/claude-501/…/scratchpad"`, a
directory that has since been wiped, and guards collisions on 2 of the 32 paths it
copies. The one at the source root (3,426 bytes) points at a directory that
exists and guards all 32. **The cured one landed**, at
`briefs/free-tree-window-letter-records.sh`.

The superseded version's only unique content is its defective guard, and that is
quoted verbatim — old and new, with the two `mktemp -d` runs that drove the
replacement — in `doors/banner-door-letter-records.md` §L9, which lands. A
`.sh` in a repository whose paths resolve to nothing is a foot-gun; the finding
survives without it.

### 0 — SKIP-UNSAFE

**No file was withheld for containing a credential or person-data.** The sweep is
recorded in the next section.

---

## The credential and person-data sweep

Ruling 3 requires it: *"The hand greps every file for credentials and person-data
before the landing."* Run over all **172** candidate files (the 216 source files
minus the 44 already-tracked duplicates), **case-insensitively**, before staging.

**Counts are given three ways because they differ**, and a sweep that reports one
number without saying which is unreadable: *files* = files with at least one match;
*lines* = matching lines summed over files; *occurrences* = matches summed over
lines. Every hit below was read in its own line before being classified.

| pattern | files | lines | occurrences | classification |
|---|---:|---:|---:|---|
| `sk-` | 9 | 26 | 29 | **all prose false positives**, and the 29 split exactly: **9** are the Codex CLI flag `--a`**`sk-`**`for-approval`; **5** are its config value `di`**`sk-`**`full-read-access`; **2** are the word "ta`sk-`completion"; **13** are door reports quoting the pattern `sk-` itself while narrating their own earlier sweeps. 9 + 5 + 2 + 13 = 29. |
| `ghp_` | 4 | 4 | 4 | four door reports listing the patterns *they* swept for. No token. |
| `AKIA` | 4 | 4 | 4 | same — door reports naming the pattern. |
| `xox` | 2 | 2 | 2 | same. |
| `BEGIN [A-Z ]*PRIVATE KEY` | 0 | 0 | 0 | — |
| `password` | 48 | 48 | 48 | **all prose false positives**, split exactly: **43** are one vitest test name inside gate captures — `> shows the RETIRED password door and the …`, one per capture file, the product's own retired-password-door feature; **5** are door reports naming the pattern. 43 + 5 = 48. |
| `api[_-]?key` | 4 | 4 | 4 | door reports naming the pattern. |
| `secret` | 10 | 14 | 15 | 8 in door reports, 3 in briefs (the product's own vocabulary), 1 in `records-2026-09-03/banner-rulings.md` (a founder ruling *about* secrets), 1 in `CODEX_FACTS.md`, and 1 in `CODEX_HELP_VERBATIM.txt` — the feature-flag row `secret_auth_storage stable false`, a flag name. 8 + 3 + 1 + 1 + 1 = 14 lines. |
| `token` | 59 | 71 | 74 | the product's `/n/{token}` opaque-link design, the Codex CLI's `--remote-auth-token-env` and `token_budget` flag names, vitest test names in captures, and door reports. **No token value.** |
| `Bearer ` | 0 | 0 | 0 | zero **case-sensitively**. Case-insensitively `bearer ` matches 3 times, all the phrase "bearer token" in a CLI flag's *description*. |
| `@gmail` | 0 | 0 | 0 | — |
| `@libration` | 0 | 0 | 0 | — |
| any e-mail address | 32 | 34 | 34 | **all 34 occurrences are `noreply@anthropic.com`**, the commit trailer, carried inside the `land-msg-*.txt` commit-message drafts and the door reports. **Not one is inside a gate capture** — `evidence/captures/` carries no e-mail address at all (`grep -ril anthropic evidence/captures/` returns nothing); an earlier draft of this row said "captures and land-msgs" and a second banner door measured it. No human address anywhere in the set. |
| a telephone number OUTSIDE the fictional register | 0 | 0 | 0 | the register is `555[ .-]?01\d\d`, from `packages/spine/pii.py`. Inside it there is **one** file, `briefs/arc-d03-dispatch-prompt.md`, with **three** occurrences on two lines — `555-0199` twice and `tel:+15550199` — the product's own demo campus-safety number, already tracked at `web/src/EmergencyHelp.tsx` and `packages/spine/tests/test_member_surface_floor.py`. This row counted **zero of every phone shape** until the records door of pull request #121 opened the file. |
| `GITHUB_TOKEN` / `GH_TOKEN` / `*_API_KEY` / `AWS_SECRET` / `PGPASSWORD` / `DATABASE_URL` | 0 | 0 | 0 | — |
| 40+ character high-entropy strings | — | — | — | **every one is a git sha or a filesystem path.** No key-shaped string. |

*A LATER LANDING HAS SINCE ADDED FILES TO `evidence/`. Every population named
in this section — the 156, the 161, the 163, the 172 — is a set fixed on
2026-09-05 by this migration, not a description of the directory's contents.
A grep over `evidence/` today returns more than any figure here, and that is
the figures being right rather than wrong: the 156 are the rows of
`manifest.tsv`, which `shasum -c` still proves un-drifted. **Every disclosure
is also an insertion** — the landing that added this note also added door
reports quoting the very strings this section counts.*

**Re-swept after staging, over 161 of the 163 files that land** — the 156 evidence
files plus the five `README.md` this migration wrote. **The two it does not cover
are this manifest and `manifest.tsv`**, and the reason is the one this file gives
for the vault count, in the paragraph beginning "Hold-close" below: a manifest that
is inside the population it measures changes the answer by stating it.

**Every figure below carries the population it was measured over. Read that label
and never this paragraph**, because they differ: the table further up is over the
**172 candidates**, and several figures below are deliberately over the 163 or over
the 156 and say so. Where a figure is given over the 156 the manifest pins, it is
because that set is proved un-drifted by `shasum -c` and no sentence of this file is
inside it — so the number cannot move when this paragraph is edited. For these three
patterns the 156 and the 161 happen to give the same answer, because the five
`README.md` files contribute **zero** of each; that is a fact about this tree and not
a property, and one `token` added to any README would part them.

**The 163-population figures for two of the three patterns are deliberately not
stated here.** Those patterns appear in this paragraph the moment it names them, so
writing the number changes the number: a draft of this passage said the `sk-` count
over the 163 was 34 and made it 35 by saying so, and gave a `token` figure true of
no tree at all. That is the law of the paragraph above, demonstrated on itself. **The
figures that hold are over the 156:** `sk-` **28**, `token` **73**, e-mail **34
occurrences across 32 files**. For a 163-population e-mail figure take the banner's,
**35 across 33** — safe to state there and not here for a structural reason rather
than a lucky one, since `fix_plan.md` is not among the 163 and this file is. For the
other two over the 163, run the grep yourself against a named commit; a number that
changes when it is written down does not belong in a record.

*(The label this replaces read "**over the 161 files that actually land**". Its
count was right — the sweep did cover 161 — and its description was wrong, since 163
land. The records door of this landing's second pull request, #120, refused it for
that. A first cure then stated the 163 figures and was refused in turn, by a banner
door, for the self-reference above. Both refusals are the same defect wearing
different clothes: a population named without being measured.)*

**What the re-sweep found.** Every pattern returns the same classification as before
staging; the two counts that fall — `sk-` 29 → 28 and `token` 74 → 73 — lose exactly
the occurrences that were in `handoff-sections/`, which does not land. E-mail
addresses over the 156: **34 occurrences**, every one the same commit-trailer
address. **Telephone numbers outside the fictional register: 0. Private keys: 0.**
Both are 0 over the 163 as well as over the 156, so the population does not matter
for them — which is true of a zero and of nothing else. **Inside the register there are
three occurrences in one file over the 156 the manifest pins, and five in two over
the 163 that land** — the second file is this manifest, which quotes them in the
table above in order to disclose them. An earlier draft said zero of every phone
shape, and its correction then said three-in-one over the landed set, which the act
of disclosing made false. **Every disclosure is also an insertion.** **But a reader who greps may not get zero, and the reason is
two things and not one.** Grepped **loosely**, as a reader would, the answer is
**three** files over the 163 and **two** over the 156 — the command kept on one
source line so a literal search for it succeeds:

    grep -rl 'BEGIN .*PRIVATE KEY' evidence/

Every one of the three is the pattern itself being quoted: this manifest's own
sweep table, and two door reports listing what they searched for. Grepped with **the
table's own stricter pattern**, `BEGIN [A-Z ]*PRIVATE KEY`, the answer is **0 over
both**, because the quoted pattern text contains a `[` and `[A-Z ]` does not match
it. So the gap is produced by the regex as much as by matches-versus-mentions: this
section learned to label its populations, and the unlabelled variable here was the
pattern. There is no key under either. **The telephone case is the same shape and came out the other way, which is
why it is worth stating rather than assuming.** A draft of this sentence said files
merely *name* `555-01` while no telephone-shaped string appears — reasoned from the
private-key case, not measured. Measured with the register's own pattern,
`555[ .-]?01\d\d`, there are **three real occurrences in one file over the 156 the
manifest pins** — two a written number and one a `tel:` link — and **five in two
over the 163**, the second being this manifest. Nothing leaks: the range is reserved,
the number is the product's own demo, and `pii-lint` admits it by design. But the
zero was wrong, and it was wrong because the pattern was assumed from a sibling
finding instead of run. **A sweep
that finds nothing still leaves its patterns in the record of the sweep**, which is
the same shape as the two IP addresses below, and a reader auditing this tree should
expect it rather than be surprised by it.

**And the instruction that produced every cure in this section, from the door
that kept refusing it:** *a cure's blast radius is the section, not the hunk.*
**Grounds here came in two kinds, in roughly equal number, and a rule that names
only one of them is a count without its population.** Six were in text no diff
had touched, sitting beside text that had; those survived every pass that read a
hunk, and the pass that read the section start to finish found four at once.
Seven were in text a cure had **just written** — both counts are a door's own
enumeration, item by item, and its reports land under `doors/` with the landing
that follows this one — and **three times a cure carried the very defect it was
curing**, including a sentence that made its own figure wrong by naming the
pattern it counted. **So read the section whole, and read hardest what the cure
itself just wrote.** **Its second half, learned by breaking it: the paragraph
you insert to record a lesson is itself a cure with the same blast radius.**
Inserting this one split a finding from its two siblings and left a fragment
spliced across the seam. **After editing anything here — including adding prose
— read this section whole, for what the edit displaced as well as for what it
says.**

**One line was read in full rather than pattern-matched**, because it announces
that it quotes a config file: `CODEX_FACTS.md` §B5, *"`~/.codex/config.toml`
exists (9087 bytes, mode 600). Non-secret keys verbatim:"*. It quotes only model
names, trust levels, plugin names and feature flags, and closes: *"No credential
printed. `~/.codex/auth.json` (4101 B, mode 600) NOT opened."* Verified: nothing
in that section is a credential.

**Hold-close content: none.** The repository's law is that vault content under
`2_Internal`, `5_Axis`, `2_Business` or `3_Data_Governance` is never reproduced
here — path citations only. Over the **156 moved files** — the population this
manifest pins and `shasum -c` proves — 42 mention the vault in 82 occurrences,
of which 72 are the gate's own `vault f17bd89` waiver line replicated across
the captures. The count is taken over the moved set and not over all 163,
because this manifest is one of the 163 and describes this sweep: stating the
count would change the count. **Two files cite vault paths, and both cite paths
only:** `CODEX_FACTS.md` (a hooks path, the INITIATE read order,
`1_Truth/CONTINUITY_CHARTER.md`, a sibling `AGENTS.md` by size, and
`1_Truth/6_Witness-Codex.md` with a truncated sha) and **this manifest**, in
the sentence above. Other landed files state the law without citing a vault
path — `BOOT_PROMPT.txt` among them — and `handoff-sections/02-walls.md`, which
states it too, does not land. **No file was refused on this ground.**

**Two IP addresses.** Over the 156 the manifest pins, both are in
`captures/ci-watch-116.txt`, in one `gh` error line. **Over the 163 that land they
are in two files** — that capture and this manifest, which quotes the line below in
order to disclose it, so a reader grepping the landed tree finds two and should.
The line:
`read tcp 192.168.1.34:59073->20.207.73.85:443: read: connection reset by peer`.
The first is an RFC 1918 private address on the founder's own LAN — not routable,
discloses nothing reachable; the second is a public GitHub API endpoint. Neither
is a credential. Recorded, not redacted, because a transcript edited after the
fact is no longer a transcript.

---

## Absolute paths that will rot

Noted, deliberately **not rewritten**. Four classes appear across the set:

1. `/Users/deepankerseth/Work/libration-campaign/…` — the source directory these
   files are leaving. Every such citation is stale the moment this lands.
2. `/Users/deepankerseth/Work/Libration AI Platform` — the repository itself, by
   absolute path. Correct today on one machine only; the whole point of this
   migration is that a clone elsewhere has a different prefix.
3. `/private/tmp/claude-501/-Users-deepankerseth-Downloads-O1-A-Docs/867fb47a-6af1-4091-a5bc-23ad94775163/scratchpad/…`
   — a session scratchpad that has already been wiped. These paths resolve to
   nothing today and are kept because *that they rotted* is itself the finding
   recorded under `scratchpad-does-not-survive`.
4. `/Users/deepankerseth/gstack/…`, `~/.codex/…`, `~/Work/Libration Docs/…` —
   tooling and vault paths outside this repository.

A transcript is evidence of what was run, at the addresses it was run at.
Rewriting the addresses would make it evidence of nothing.

---

## What the checker needs

`exchange/check_handoff.py` — tracked, and byte-identical to the source copy —
asserts that ten paths exist **outside** the repository:

```python
REPO = "/Users/deepankerseth/Work/Libration AI Platform"
WORK = "/Users/deepankerseth/Work/libration-campaign"

WORK_MUST_EXIST = [
    ("CODEX_FACTS.md", "§6"), ("CODEX_HELP_VERBATIM.txt", "§6"),
    ("captures", "§7.2"), ("doors", "§7.2"),
    ("captures/README-captures.md", "§4.4"),
    ("briefs/arc-f010a-dispatch-prompt.md", "§1.4 item 1"),
    ("briefs/door-f010a-prompt.md", "§1.4 item 1"),
    ("briefs/free-tree-window-freeze-remainder.sh", "§4.2 · the code-shaped window"),
    ("NEXT_FREE.md", "§2.4 · the spent-resources ledger"),
    ("free-tree-window-letter-records.sh", "§4.2"),
]
```

That `WORK` line is the defect ruling 3 names. **Nine of the ten paths resolve
unchanged** once the tree lands, so the cure is two lines:

```python
WORK = os.path.join(REPO, "evidence")          # was the absolute ~/Work path
...
    ("briefs/free-tree-window-letter-records.sh", "§4.2"),   # was at the WORK root
```

The tenth moved because its kind moved: the twelve other `free-tree-window-*.sh`
scripts live under `briefs/`, and splitting one file of a kind into a different
directory because of the week it was written is the rot this migration exists to
undo. Line 142's driver — *"one past the highest `SPINE_TEST_WORKER` in any brief
under `briefs/`"* — is unaffected: `briefs/` still holds every brief, and now
holds three more, so **re-derive the id rather than trusting any number**.

**This is a change to a tracked file, and it will not be made.** `evidence/README.md`
carries the ruling: **it is superseded, not repointed** — `tools/session.py verify`
replaces the checker in the landing that follows this one and reads these paths
repo-relative, so it is deleted there rather than mended, with a cross-reference kept
for anyone who needs the history after the file is gone. At this commit the checker is
untouched and its `WORK` is still the absolute campaign path. The two-line cure above
is recorded as the fix that *would* have applied, not as work outstanding; an earlier
draft left it standing as a live prescription that the sibling file says will never be
applied, which a fifth records door caught.

---

## What this costs the repository

Measured at `b677677`, clean tree, before the landing.

| | before | landing | after |
|---|---:|---:|---:|
| tracked files | 692 | +163 | 855 (+23.6%) |
| tracked bytes | 17,220,741 | +3,176,619 moved (the seven navigation files add more, and **this file does not say how much**: it is one of the seven and is the largest of them, so any edit to this sentence moves the number it would state. A draft said "roughly 75 KB" and three rounds of cures then grew this file past it. Measure it where the answer cannot move under you — `wc -c` over the five `README.md`, this manifest and `manifest.tsv`, from outside this file) | **20,397,360 from the moved files alone — about 20.4 MB, +18.4%.** That floor cannot drift: it is `17,220,741 + 3,176,619`, and a manifest row never changes. The true after-figure is larger by the seven authored files and **is not stated here**, for the same reason their total is not — this file is one of them and the largest, so any cure to this sentence moves the number it would state. Measure it from outside: `git ls-tree -r -l <merge sha> \| awk '{s+=$4} END {print s}'`. An earlier draft read *about 20.5 MB (+18.9%)*; **both halves of that cell were reproduced only by the retired 76,332** — the navigation total a records door measured before three rounds of cures grew this file past it. The stale figure was emptied out of the parenthetical beside it and left standing in the cell it had produced, which a fifth records door caught. |

*Definitions: "tracked files" is `git ls-files \| wc -l`; "tracked bytes" is the sum
of `stat` sizes over those paths. The +163 is the whole staged tree — the 156
evidence files plus the seven this migration authored.*

The **on-disk** cost is much smaller than the byte count suggests. `gzip -9`
over the concatenated tree is **about 0.70 MiB** — the exact byte count is
concatenation-order dependent and moves whenever a navigation file is edited,
so it is not quoted, an upper bound on what git stores: the captures are 43
runs of the same script and delta-compress heavily. `git count-objects -vH`
reported 7,930 loose objects / 195.26 MiB when this was written and reports more
now — every refused gate round adds objects, so the figure is not quotable and is
left as the reading it was. What does reproduce is the conclusion: `in-pack: 0`,
`packs: 0` — the repository has never been
packed, so a `git gc` would dwarf this addition either way.

**Is any single file large enough to be worth excluding? No.** The largest file
landing is `doors/banner-door-handoff.md` at **79,292 bytes**. The repository
already tracks `fix_plan.md` at **1,285,736 bytes** — sixteen times larger — plus
four other files above 250 KB. Nothing here is remotely near the scale at which
exclusion would be worth the loss of the record. There are no binaries, no
generated bundles, and no file this migration would rather leave out.

**Where the bytes are:** `captures/` is 2,264,119 of the 3,176,619 evidence bytes
(71%), and 43 of those files are one script's output. If this set is ever
trimmed, that is where the redundancy lives — but a gate transcript is the only
proof a gate ran, and this campaign has already lost one to a wiped directory.
