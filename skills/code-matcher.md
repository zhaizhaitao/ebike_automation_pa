# Code Matcher Skill

This skill provides expertise in calculating similarity between eBike orders and recommending the most similar historical orders for code reuse.

## Expertise Domain

- Multi-dimensional similarity calculation
- Historical order analysis
- Intelligent matching algorithms
- Recommendation ranking and explanation

## Similarity Calculation Strategy

### Multi-Dimensional Scoring

Orders are compared across 5 dimensions with weighted importance:

| Dimension | Weight | Description |
|-----------|--------|-------------|
| Protocol Type | 40% | Most critical - same protocol means similar communication logic |
| Special Requirements | 30% | Features like dual-drive, dual-battery significantly affect code |
| Parameter Items | 20% | Which parameters are configured (speed, battery, assist, etc.) |
| Parameter Ranges | 8% | Actual value ranges (speed 0-25 vs 0-32 km/h) |
| Default Values | 2% | Specific default settings |

### Algorithm Implementation

```python
def calculate_similarity(current_order: Dict, history_order: Dict) -> float:
    """
    Calculate similarity score between two orders (0.0 - 1.0)
    
    Args:
        current_order: Current order specification
        history_order: Historical order specification
    
    Returns:
        similarity_score: 0.0 (completely different) to 1.0 (identical)
    """
    score = 0.0
    
    # Dimension 1: Protocol Type (40%)
    if current_order['protocol_type'] == history_order['protocol_type']:
        score += 0.40
    elif protocol_family_match(current_order['protocol_type'], 
                               history_order['protocol_type']):
        # Same family but different variant (e.g., CAN-溧水 vs CAN-BF)
        score += 0.20
    
    # Dimension 2: Special Requirements (30%)
    current_reqs = set(current_order.get('special_requirements', []))
    history_reqs = set(history_order.get('special_requirements', []))
    
    if current_reqs and history_reqs:
        req_similarity = jaccard_similarity(current_reqs, history_reqs)
        score += 0.30 * req_similarity
    elif not current_reqs and not history_reqs:
        score += 0.30  # Both have no special requirements
    
    # Dimension 3: Parameter Items (20%)
    current_params = set(current_order.get('parameter_items', []))
    history_params = set(history_order.get('parameter_items', []))
    
    if current_params and history_params:
        param_similarity = jaccard_similarity(current_params, history_params)
        score += 0.20 * param_similarity
    
    # Dimension 4: Parameter Ranges (8%)
    range_score = calculate_range_similarity(
        current_order.get('parameter_ranges', {}),
        history_order.get('parameter_ranges', {})
    )
    score += 0.08 * range_score
    
    # Dimension 5: Default Values (2%)
    default_score = calculate_default_similarity(
        current_order.get('defaults', {}),
        history_order.get('defaults', {})
    )
    score += 0.02 * default_score
    
    return score


def jaccard_similarity(set1: set, set2: set) -> float:
    """
    Calculate Jaccard similarity coefficient
    
    Jaccard = |A ∩ B| / |A ∪ B|
    """
    if not set1 and not set2:
        return 1.0
    if not set1 or not set2:
        return 0.0
    
    intersection = len(set1 & set2)
    union = len(set1 | set2)
    
    return intersection / union if union > 0 else 0.0


def protocol_family_match(protocol1: str, protocol2: str) -> bool:
    """
    Check if two protocols belong to same family
    
    Examples:
        CAN-溧水协议 and CAN-BF协议 → Same family (CAN)
        UART-5S and UART-A1 → Same family (UART)
    """
    family1 = protocol1.split('-')[0] if '-' in protocol1 else protocol1
    family2 = protocol2.split('-')[0] if '-' in protocol2 else protocol2
    
    return family1.upper() == family2.upper()


def calculate_range_similarity(ranges1: Dict, ranges2: Dict) -> float:
    """
    Calculate similarity of parameter ranges
    
    Example:
        speed: (0, 25) vs (0, 32) → High similarity (overlapping ranges)
        voltage: (36, 52) vs (48, 60) → Medium similarity (partial overlap)
    """
    if not ranges1 or not ranges2:
        return 0.0
    
    common_keys = set(ranges1.keys()) & set(ranges2.keys())
    
    if not common_keys:
        return 0.0
    
    total_similarity = 0.0
    
    for key in common_keys:
        r1 = ranges1[key]
        r2 = ranges2[key]
        
        if isinstance(r1, tuple) and isinstance(r2, tuple):
            # Numeric range comparison
            min1, max1 = r1
            min2, max2 = r2
            
            overlap_min = max(min1, min2)
            overlap_max = min(max1, max2)
            
            if overlap_min >= overlap_max:
                # No overlap
                similarity = 0.0
            else:
                overlap = overlap_max - overlap_min
                union = max(max1, max2) - min(min1, min2)
                similarity = overlap / union if union > 0 else 0.0
            
            total_similarity += similarity
    
    return total_similarity / len(common_keys) if common_keys else 0.0


def calculate_default_similarity(defaults1: Dict, defaults2: Dict) -> float:
    """
    Calculate similarity of default values
    """
    if not defaults1 or not defaults2:
        return 0.0
    
    common_keys = set(defaults1.keys()) & set(defaults2.keys())
    
    if not common_keys:
        return 0.0
    
    matches = sum(1 for key in common_keys 
                  if defaults1[key] == defaults2[key])
    
    return matches / len(common_keys)
```

## Finding Top Matches

```python
def find_top_matches(current_order: Dict, 
                    customer_history: List[Dict], 
                    top_n: int = 3) -> List[tuple]:
    """
    Find top N most similar historical orders
    
    Args:
        current_order: Current order specification
        customer_history: List of historical orders for same customer
        top_n: Number of recommendations to return
    
    Returns:
        List of (order, similarity_score, explanation) tuples
    """
    if not customer_history:
        return []
    
    scored_orders = []
    
    for history_order in customer_history:
        score = calculate_similarity(current_order, history_order)
        explanation = generate_match_explanation(current_order, 
                                                 history_order, 
                                                 score)
        scored_orders.append((history_order, score, explanation))
    
    # Sort by score descending
    scored_orders.sort(key=lambda x: x[1], reverse=True)
    
    return scored_orders[:top_n]


def generate_match_explanation(current: Dict, 
                               history: Dict, 
                               score: float) -> str:
    """
    Generate human-readable explanation of why orders match
    
    Returns:
        explanation: Multi-line string explaining match reasons
    """
    reasons = []
    
    # Protocol match
    if current['protocol_type'] == history['protocol_type']:
        reasons.append(f"✓ 协议完全匹配: {current['protocol_type']}")
    elif protocol_family_match(current['protocol_type'], 
                               history['protocol_type']):
        reasons.append(f"⚠ 协议族相同: {current['protocol_type']} vs {history['protocol_type']}")
    else:
        reasons.append(f"✗ 协议不同: {current['protocol_type']} vs {history['protocol_type']}")
    
    # Special requirements
    current_reqs = set(current.get('special_requirements', []))
    history_reqs = set(history.get('special_requirements', []))
    
    common_reqs = current_reqs & history_reqs
    missing_reqs = current_reqs - history_reqs
    extra_reqs = history_reqs - current_reqs
    
    if common_reqs:
        reasons.append(f"✓ 共同特殊要求: {', '.join(common_reqs)}")
    if missing_reqs:
        reasons.append(f"⚠ 需要新增: {', '.join(missing_reqs)}")
    if extra_reqs:
        reasons.append(f"ℹ 可能需要移除: {', '.join(extra_reqs)}")
    
    # Parameter comparison summary
    current_params = set(current.get('parameter_items', []))
    history_params = set(history.get('parameter_items', []))
    
    param_match_rate = (len(current_params & history_params) / 
                       len(current_params | history_params) 
                       if current_params or history_params else 0)
    
    reasons.append(f"ℹ 参数项匹配度: {param_match_rate:.0%}")
    
    return "\n".join(reasons)
```

## Comparison Table Generation

```python
def generate_comparison_table(matches: List[tuple], 
                             current_order: Dict) -> str:
    """
    Generate Markdown comparison table for top matches
    
    Args:
        matches: List of (order, score, explanation) from find_top_matches
        current_order: Current order for comparison
    
    Returns:
        markdown_table: Formatted comparison table
    """
    if not matches:
        return "未找到相似的历史订单"
    
    md = "## 相似订单推荐 (Top 3)\n\n"
    
    for i, (order, score, explanation) in enumerate(matches, 1):
        md += f"### 推荐 {i}: {order['spec_number']} (相似度: {score:.1%})\n\n"
        md += f"**订单信息**:\n"
        md += f"- 规格书号: {order['spec_number']}\n"
        md += f"- 协议类型: {order['protocol_type']}\n"
        md += f"- 特殊要求: {', '.join(order.get('special_requirements', ['无']))}\n"
        md += f"- 固件版本: {order.get('firmware_version', '未知')}\n"
        md += f"- 订单路径: {order.get('order_path', '未知')}\n"
        md += f"- Git分支: {order.get('git_branch', '未知')}\n\n"
        
        md += f"**匹配分析**:\n"
        md += explanation + "\n\n"
        
        md += f"**差异点**:\n"
        differences = generate_difference_list(current_order, order)
        md += differences + "\n\n"
        
        md += "---\n\n"
    
    return md


def generate_difference_list(current: Dict, history: Dict) -> str:
    """
    Generate list of key differences between orders
    """
    differences = []
    
    # Protocol differences
    if current['protocol_type'] != history['protocol_type']:
        differences.append(
            f"- 协议: {history['protocol_type']} → {current['protocol_type']}"
        )
    
    # Special requirements differences
    current_reqs = set(current.get('special_requirements', []))
    history_reqs = set(history.get('special_requirements', []))
    
    new_reqs = current_reqs - history_reqs
    if new_reqs:
        differences.append(f"- 新增要求: {', '.join(new_reqs)}")
    
    removed_reqs = history_reqs - current_reqs
    if removed_reqs:
        differences.append(f"- 移除要求: {', '.join(removed_reqs)}")
    
    # Parameter range differences
    current_ranges = current.get('parameter_ranges', {})
    history_ranges = history.get('parameter_ranges', {})
    
    for key in set(current_ranges.keys()) | set(history_ranges.keys()):
        if key not in history_ranges:
            differences.append(f"- 新增参数: {key} = {current_ranges[key]}")
        elif key not in current_ranges:
            differences.append(f"- 移除参数: {key}")
        elif current_ranges[key] != history_ranges[key]:
            differences.append(
                f"- 参数变化: {key} = {history_ranges[key]} → {current_ranges[key]}"
            )
    
    return "\n".join(differences) if differences else "- 无显著差异"
```

## Reading Order Index

```python
def read_order_index(index_path: str) -> List[Dict]:
    """
    Parse customer order index file
    
    Args:
        index_path: Path to 订单索引.md file
    
    Returns:
        orders: List of order dictionaries
    """
    if not os.path.exists(index_path):
        return []
    
    orders = []
    
    with open(index_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Parse Markdown sections
    # Each order is in format:
    # ### N. {spec_number} ({date})
    # - **协议类型**: ...
    # - **参数项**: ...
    # ...
    
    import re
    
    order_sections = re.split(r'^###\s+\d+\.', content, flags=re.MULTILINE)[1:]
    
    for section in order_sections:
        order = {}
        lines = section.strip().split('\n')
        
        # First line: spec number and date
        first_line = lines[0].strip()
        match = re.match(r'(.+?)\s+\((.+?)\)', first_line)
        if match:
            order['spec_number'] = match.group(1).strip()
            order['date'] = match.group(2).strip()
        
        # Parse bullet points
        for line in lines[1:]:
            if line.startswith('- **'):
                match = re.match(r'-\s+\*\*(.+?)\*\*:\s*(.+)', line)
                if match:
                    key = match.group(1).strip()
                    value = match.group(2).strip()
                    
                    if key == '协议类型':
                        order['protocol_type'] = value
                    elif key == '参数项':
                        order['parameter_items'] = [
                            p.strip() for p in value.split('、')
                        ]
                    elif key == '特殊要求':
                        order['special_requirements'] = [
                            r.strip() for r in value.split('、')
                        ]
                    elif key == '固件路径':
                        order['firmware_path'] = value
                    elif key == 'Git分支':
                        order['git_branch'] = value
        
        if order:
            orders.append(order)
    
    return orders
```

## Best Practices

1. **Weight Protocol Heavily** - Protocol type is the strongest indicator of code similarity (40%)
2. **Special Requirements Matter** - Features like dual-drive require significant code changes (30%)
3. **Provide Explanations** - Always explain WHY orders match, not just the score
4. **Show Differences** - Help users understand what needs to change
5. **Consider Recency** - If scores are very close, prefer more recent orders (fresher code)
6. **Validate Results** - Ensure top match makes sense before recommending

## Edge Cases

### No Historical Orders
```python
if not customer_history:
    print("该客户没有历史订单")
    print("建议:")
    print("1. 从其他客户的相似订单复制")
    print("2. 从模板代码开始")
    # Offer to search across all customers
```

### All Low Scores
```python
max_score = max(score for _, score, _ in matches) if matches else 0

if max_score < 0.3:
    print("⚠️ 警告: 所有历史订单相似度较低")
    print("建议:")
    print("1. 手动选择参考代码")
    print("2. 从头开发新功能")
```

### Ties in Scores
```python
# If top scores are very close (within 5%), show all
close_matches = [m for m in matches if abs(m[1] - matches[0][1]) < 0.05]

if len(close_matches) > 1:
    print(f"发现 {len(close_matches)} 个相似度接近的订单")
    print("建议选择最新的订单作为基础")
```

## Integration Example

```python
# Load skill
load_skill("code-matcher")

# Parse current order
current_order = parse_current_order("订单/规格书/规格书解析.md")

# Read historical orders
index_path = "订单/富士达自行车/订单索引.md"
history_orders = read_order_index(index_path)

# Find matches
matches = find_top_matches(current_order, history_orders, top_n=3)

# Generate comparison
comparison_table = generate_comparison_table(matches, current_order)

# Display and get user selection
print(comparison_table)
selection = input("选择推荐订单 (1-3): ")
```

## Testing Checklist

- ✅ Identical orders score 1.0
- ✅ Completely different orders score < 0.3
- ✅ Protocol mismatch significantly reduces score
- ✅ Special requirements properly weighted
- ✅ Handles empty historical orders gracefully
- ✅ Explanation strings are clear and helpful
- ✅ Markdown tables render correctly
- ✅ Chinese characters display properly
