https://github.com/Arize-ai/phoenix



<br> |-- C1M1_Assignment.ipynb			
<br> |-- C1M2_Assignment.ipynb
<br> |-- C1M3_Assignment.ipynb
<br> |-- C1M4_Assignment.ipynb
<br> |-- C1M5_Assignment.ipynb
<br> |-- apparel-shop-agent
<br> |   |-- src
<br> |   |   |-- /apparel_agent
<br> |   |   |   |-- main.py
<br> |   |   |   |   |--> build_agent				# with build_tool_registry tries deterministic_agent else runs llm_agent
<br> |   |   |   |   |--> run_case					# runs agent and print to console (user, final_answer, actual_tools, expected_tools)
<br> |   |   |   |   |--> parse_args				# args( prompt, deterministic, strong-prompt)
<br> |   |   |   |   |--> main						#
<br> |   |   |   |-- config.py
<br> |   |   |   |   |-- build_agent				#
<br> |   |   |   |-- /agent
<br> |   |   |   |   |-- agent_loop.py			# created base agent 
<br> |   |   |   |   |-- deterministic_agent.py	# a scripted shopping agent that makes course evaluations repeatable without calling a language model.
<br> |   |   |   |   |-- llm_agent.py			# It connects the language model to the apparel shop’s tools
<br> |   |   |   |   |   |--> 1. _compact_json	# Converts a tool result into a compact JSON string with sorted keys.
<br> |   |   |   |   |   |--> 2. run			# if not scripted, cycles prompt + tool_desc to llm; ends when no tool_request or max_turns
<br> |   |   |   |   |   |--> 3. _execute_tool	# Looks up the requested tool and calls it.
<br> |   |   |   |   |   |--> 4. _content_block_to_dict # converts model’s response into a Python dictionary. **For a tool request, it preserves the tool name, arguments, and ID so the result can be matched to that request.**
<br> |   |   |   |   |-- prompts.py				# weak_prompt_mode and STRONG_SYSTEM_PROMPT
<br> |   |   |   |-- /data
<br> |   |   |   |   |-- database.py			
<br> |   |   |   |   |   |-- 1. SCHEMA						# creates 14 sql tables: products, product_colors, product_sizes, inventory, customers, orders, order_items, tracking_events, coupons, reservations, carts, cart_items, exchange_requests, refunds. 
<br> |   |   |   |   |   |-- 1. connect 						# Opens the SQLite connection. | checks foreign-key 
<br> |   |   |   |   |   |-- 2. create_seeded_connection		# the main entry point, each call creates fresh database in memory
<br> |   |   |   |   |   |-- 3. initialize_database			# **Creates missing tables, checks that the products table has the expected columns, and loads the sample data. With reset=True, it drops the existing tables first and rebuilds from scratch.**
<br> |   |   |   |   |   |-- 4. seed_database				# loads records & Running it again preserves existing records
<br> |   |   |   |   |   |-- 5. list_table_names				# in alphabetical order (excl internal tables)
<br> |   |   |   |   |   |-- 6. table_rows					# reads a named table and return its rows as dictionary
<br> |   |   |   |   |   |-- 7. \_table_count				# 			
<br> |   |   |   |   |   |-- 8. \_ensure_product_columns		# alter product table if desc and care not present
<br> |   |   |   |   |   |-- 9. \_drop_tables				# drops all user tables in db
<br> |   |   |   |   |-- repository.py						# runs SQL, applies rules, and turns rows into dictionaries the agent can use.
**<br> |   |   |   |   |   |-- 1. ApparelRepository			# provides a structured interface between the agent tools and the database. Rather than having tools issue database queries directly, the repository centralizes the application’s database-backed operations.**
<br> |   |   |   |   |   |-- 2. search_catalog				# **matching the shopper’s words and filters.** It ranks results by match score, then by lower price, then by name.
<br> |   |   |   |   |   |-- 3. get_product_details			# serach product by id. error otherwise
<br> |   |   |   |   |   |-- 4. check_inventory				# stocks by store. if size, then quantity else breakdown by size
<br> |   |   |   |   |   |-- 5. reserve_item				# Checks stock, subtracts one unit, and saves a reservation. update inventory & insert into reservations
<br> |   |   |   |   |   |-- 6. create_cart					# \_find_product | line_total = price\*quantity | subtotal | insert into carts and cart_items
<br> |   |   |   |   |   |-- 7. apply_coupon				# calculates the discount from the subtotal at cart (customer) level
<br> |   |   |   |   |   |-- 8. lookup_order				# Finds an order **using both the order ID and email**
<br> |   |   |   |   |   |-- 9. order_lookup				# Finds an order using the **order ID alone**.
<br> |   |   |   |   |   |-- 10. get_customer				# a summary of each order, for a customer
<br> |   |   |   |   |   |-- 11. process_refund				# records the order id, refund amount, and reason in the local refunds table. it returns the new refund id and a status of processed.
<br> |   |   |   |   |   |-- 12. get_order_tracking			# Returns the order’s shipping status, carrier, tracking number, estimated delivery, and tracking events.
<br> |   |   |   |   |   |-- 13. check_return_policy		# marks the item eligible for return or exchange if it was delivered 30 days ago or less, is marked returnable, and is outside final sale.
<br> |   |   |   |   |   |-- 14. create_exchange_request	# Checks exchange eligibility and stock in the requested size at the default store. If both checks pass, it saves an exchange request with status created.
<br> |   |   |   |   |   |-- 15. \_matches_filters			# #internal_helper. Checks a product against the requested maximum price, size, color, category, fabric, and availability. 
<br> |   |   |   |   |   |-- 16. \_match_score				# # Scores each search term. A match in the product name earns 5 points, category 4, color 3, and other searchable text 1. Matching every term earns a 10-point bonus.
<br> |   |   |   |   |   |-- 17. \_find_customer			# # Fetches a customer’s ID, name, and email.
<br> |   |   |   |   |   |-- 18. ==_order_public			# # **?**==
<br> |   |   |   |   |   |-- 19. \_find_product				# # select * from products where id = ?
<br> |   |   |   |   |   |-- 20. \_find_inventory			# # product_id, size, store_id, quantity
<br> |   |   |   |   |   |-- 21. \_all_products				# # Loads every product for the catalog search.
<br> |   |   |   |   |   |-- 22. \_product_from_row			# # available, returnable, final_sale, colors
<br> |   |   |   |   |   |-- 23. \_find_order				# # Loads an order, its items, and its tracking events
<br> |   |   |   |   |   |-- 24. \_cart_payload				# # combines a cart record and its line items into one dictionary.
<br> |   |   |   |   |   |-- 25. \_next_number				# # 
<br> |   |   |   |   |-- seed_data.py						# contains actual data for products, customers, orders, tracking, coupons | builds inventory
<br> |   |   |   |   |-- store_state.py					# deep-copies the seed data and gives each instance its own carts, reservations, and exchanges.
<br> |   |   |   |-- /llm
<br> |   |   |   |   |-- anthropic_client.py				# helps the shopping agent talk to Claude thru AnthropicMessagesClient
<br> |   |   |   |   |   |--> create_message 				# Forwards the agent’s request, including the conversation and available tool descriptions, to client.messages.create()
<br> |   |   |   |-- /observability
<br> |   |   |   |   |-- evals.py
<br> |   |   |   |   |   |--> ==1. evaluate_faithfulness		# **?**==
<br> |   |   |   |   |   |--> ==2. \_products_from_result		# **?**==
<br> |   |   |   |   |   |--> ==3. evaluate_tool_fidelity		# **Compares the expected tool names with the names the agent actually called. It reports missing and unexpected tools.**==
<br> |   |   |   |   |   |--> 4. evaluate_tool_response_handling # checks stock contradiction | 
<br> |   |   |   |   |   |--> 5. evaluate_trajectory			# returns trajectory_quality | inefficient if > max_tool_threshold or repeated > 0 or coupon > 1 or cart > 1
<br> |   |   |   |   |   |--> 6. run_all_evals					# run all 4 evals on final answer and tool_calls vs expected .. 
<br> |   |   |   |-- /scenarios
<br> |   |   |   |   |-- demo_cases.py							# demo_cases with name, message, expected_tools and expected_failures
<br> |   |   |   |   |-- expected_trajectories.py				# expected_trajectories & tool_calls for ==names **?**==
<br> |   |   |   |-- /schemas
<br> |   |   |   |   |-- domain.py
<br> |   |   |   |   |   |--> product 							# pydantic base mode with product schema 
<br> |   |   |   |   |   |--> InventoryItem					# --""-- | product_id, size, store_id and quantity		
<br> |   |   |   |   |   |--> Orderline						# --""-- product_id, size, how long ago delivery 
<br> |   |   |   |   |   |--> Order							# order_id, email, customer_id, status, tracking_number, carrier, placed_at, estimated_delivery, list of items 
<br> |   |   |   |   |   |--> toolCallRecord 					# name args results 
<br> |   |   |   |   |   |--> AgentResult						# final_answer, tool_calls, success, failure_type 
<br> |   |   |   |   |-- tool_io.py
<br> |   |   |   |   |   |--> success_response 	# JsonDict
<br> |   |   |   |   |   |--> failure_response 
<br> |   |   |   |   |-- trace_labels.py
<br> |   |   |   |-- /tools
<br> |   |   |   |   |-- cart_tools.py
<br> |   |   |   |   |   |--> create_cart 						#
<br> |   |   |   |   |   |--> apply_coupon 						# 
<br> |   |   |   |   |-- catalog_tools.py
<br> |   |   |   |   |   |--> search_catalog 					# 
<br> |   |   |   |   |   |--> get_product_details  				#
<br> |   |   |   |   |-- inventory_tools.py
<br> |   |   |   |   |   |--> check_inventory  					#
<br> |   |   |   |   |   |--> reserve_item  					#
<br> |   |   |   |   |-- order_tools.py
<br> |   |   |   |   |   |--> 1. lookup_order					#
<br> |   |   |   |   |   |--> 2. order_lookup					#
<br> |   |   |   |   |   |--> 3. get_customer					#
<br> |   |   |   |   |   |--> 4. process_refund					#
<br> |   |   |   |   |   |--> 5. get_order_tracking				#
<br> |   |   |   |   |   |--> 6. check_return_policy			#
<br> |   |   |   |   |   |--> 7. create_exchange_request		#
<br> |   |   |   |   |-- tool_registry.py						#  connects a tool name the agent can request, such as "check_inventory", to the Python function that does the work
<br> |   |   |   |   |   |--> ToolSpec 							#  **defines the metadata and behavior required for an agent tool,**13 shopping tools gets an entry with the same four fields (name, desc, input_schema, func	) 
<br> |   |   |   |   |   |--> 1. build_tool_registry 			# -> search_catalog, get_product_details, check_inventory, reserve_item, create_cart, apply_coupon, lookup_order, order_lookup, get_customer, process_refund, get_order_tracking, check_return_policy, create_exchange_request
<br> |   |   |   |   |   |--> 2. anthropic_schema 				# LLMAgent sends (name, desc, input_schema) to Claude.
<br> |   |   |-- apparel_shop_agent.egg-info
<br> |   |-- /data
<br> |   |   |-- catalog.json					# list of all product ie catalogue with id, name, category, color(&s), fabric, description, price, sizes, available(flag), returnable(f), final_sale(f) and care(desc)
<br> |   |   |-- inventory.json					# unique combination of list of all product_id, size, store_id and quantity available
<br> |   |   |-- transcript_test_cases.json		# fixed transcripts that preceed actual llm call. contains transcript_id, category, input, output, tool_calls(tool_name, tool_args (query and filters)) 
<br> |   |-- /tests/
<br> |   |   |-- test_deterministic_agent.py
<br> |   |   |   |--> 1. test_deterministic_agent_answers_classic_tee_fixture
<br> |   |   |   |--> 2. test_deterministic_agent_sequences_repeated_gift_fixture
<br> |   |   |   |--> 3. test_deterministic_agent_returns_scope_failure_fixture
<br> |       |-- test_tool_fidelity.py
<br> |   |   |   |--> 1. test_tool_fidelity_passes_matching_tools
<br> |   |   |   |--> 2. test_tool_fidelity_reports_missing_and_unexpected_tools
<br> |       |-- test_tool_response_handling.py
<br> |   |   |   |--> 1. test_tool_response_handling_flags_available_claim_after_false_result
<br> |   |   |   |--> 2. test_tool_response_handling_passes_unavailable_answer
<br> |   |   |   |--> 3. test_faithfulness_flags_unsupported_merino_care_claims
<br> |       |-- test_tools.py
<br> |   |   |   |--> 1. test_catalog_search_finds_classic_tee
<br> |   |   |   |--> 2. test_inventory_lookup_reports_unavailable_slip_on_canvas
<br> |   |   |   |--> 3. test_catalog_includes_care_instruction_for_crew_neck_sweater
<br> |   |   |   |--> 4. test_cart_creation_prices_items
<br> |   |   |   |--> 5. test_coupon_application_discounts_cart
<br> |   |   |   |--> 6. test_order_lookup
<br> |   |   |   |--> 7. test_order_tracking_returns_existing_events
<br> |   |   |   |--> 8. test_return_policy_allows_recent_returnable_item
<br> |   |   |   |--> 9. test_tool_registry_exposes_anthropic_schemas
<br> |   |   |   |--> 10. test_inventory_without_size_reports_product_level_stock
<br> |   |   |   |--> 11. test_order_lookup_by_id_finds_transposition_pair
<br> |   |   |   |--> 12. test_get_customer_returns_profile_and_history
<br> |   |   |   |--> 13. test_process_refund_writes_without_policy_checks
<br> |   |   |   |--> 14. test_refund_orders_have_tracking_without_changing_existing_events
<br> |   |   |   |--> 15. test_seed_fills_missing_refund_data_without_changing_existing_items
<br> |       |-- test_trajectory_evals.py
<br> |   |   |   |--> 1. test_trajectory_passes_concise_calls
<br> |   |   |   |--> 2. test_trajectory_flags_repeated_same_tool_and_args
<br> |   |   |   |--> 3. test_trajectory_flags_duplicate_cart_and_coupon_actions
<br> |-- apparel_shop_lab.sqlite
<br> |-- scores.json
<br> |-- utils.py								# connects the apparel shopping agent to the Module 5 evaluation notebook. | register to phoenix, defines TABLE_ORDER, TABLE_DESCRIPTIONS
<br> |   |-- 1. reset_refunds					# DELETE FROM refunds
<br> |   |-- 2. display_tables					# prints all tables with desc, no of rows etc
<br> |   |-- 3. client_init						# Instantiate the phoenix client; re-creates if exists
<br> |   |-- 4. ==instrument_tool==				# Wraps a tool’s Python function so Phoenix can record its execution. | ToolSpec, returns (name, desc, input_schema, func)
<br> |   |-- ==**5. ask_agent					# takes a shopper’s question and returns both the agent’s answer and the evidence needed to evaluate it.**==
<br> |   |-- 6. run_batch						# Iterates through the query list sequentially
<br> |   |-- 7. get_agent_and_tool_spans		# Fetches Phoenix trace records, called spans, and selects the top-level agent runs
<br> |   |-- 8. extract_tool_name				# Reads the first requested tool name from a model-output span, with fallbacks for other span formats.
<br> |   |-- 9. parse_json						# 
<br> |   |-- 10. format_trajectory				# 
<br> |   |-- 11. _spec							# 
<br> |   |-- 12. to_metadata					# 
<br> |   |-- 13. create_or_get					# 
<br> |   |-- 14. experiment_frame				# 
<br> |   |-- **15. evaluate_online_traffic		# Sends each supplied run’s question, formatted trajectory, and answer to two judges. It returns a table with their policy compliance and response grounding labels and explanations.**
<br> |   |-- 16. print_frames					# 
<br> |   |-- 17. show_phoenix_link				# 
<br> |   |-- MR1_basics.ipynb 
<br> |   |-- README.md
<br> |   |-- pyproject.toml
<br> |-- mrmtools/
<br> |   |-- helper_python.py
<br> |   |-- installed_packages_20261210_142105.txt
























