# Do not claim the unread provider-error frame

T0, off-cliff, exchange-only root preparation. Unit-v3 ran all17 tests:16 passed; the final method failed in its error/refusal late fixture because the actual final observation was first_progress with no error code. It had already observed the refusal. Original results remain preserved.

The selected client applies and publishes frame3, then treats Anthropic message_delta as progress. dog.progressed() observes the existing first_progress decision and raises before the next loop read. Frame4 in the real peer is an API-error frame, but sending a frame is not proof the client observed it. The root and independent reviewer traced client.py lines1006-1023 and the actual peer frames.

This successor changes only two method bodies: direct_case requires actual final frame3 and first_progress/None for that branch; the final test demands exactly additional frame_count/stream_bytes/refusal_signals and explicitly no changed exit/error fields. The separate ordinary error_refusal call still establishes transport_error plus refusal when its actual error frame is read. Sixteen test methods and every other helper remain AST-identical. All product/SQL/runtime/clocks/IDs, real three folds, ACK relay, seventeen-method cohort and guard contract are unchanged. No runtime result is claimed. Independent review and enabling remain required.
