import React, { useState, useEffect } from 'react';
import './App.css';

function App() {
  const [quiz, setQuiz] = useState(null);
  const [feedback, setFeedback] = useState(null); // 'correct' or 'wrong'
  const [loading, setLoading] = useState(true);
  const [showAddWord, setShowAddWord] = useState(false);
  const [showStats, setShowStats] = useState(false);
  const [showCongrats, setShowCongrats] = useState(false);
  const [stats, setStats] = useState(null);
  const [newVerb, setNewVerb] = useState({ base_form: '', past_tense: '', type: 'irregular' });
  const [allVerbs, setAllVerbs] = useState([]);
  const [selectedType, setSelectedType] = useState('irregular');
  const [showVerbList, setShowVerbList] = useState(false);
  const [suggestions, setSuggestions] = useState([]);
  const [questionCount, setQuestionCount] = useState(0);
  const [editingVerb, setEditingVerb] = useState(null);
  const [editForm, setEditForm] = useState({ base_form: '', past_tense: '', type: 'irregular' });

  const fetchQuiz = async () => {
    setLoading(true);
    setFeedback(null);
    try {
      // 开发环境通常是 localhost:8000，生产环境是相对路径
      const res = await fetch('/api/quiz');
      const data = await res.json();
      setQuiz(data);
    } catch (e) {
      console.error("Failed to fetch", e);
    }
    setLoading(false);
  };

  const fetchStats = async () => {
    try {
      const res = await fetch('/api/stats');
      const data = await res.json();
      setStats(data);

      // Check if user just finished initial 5 verbs
      if (data.practiced === 5 && !showCongrats && questionCount >= 5) {
        setShowCongrats(true);
      }
    } catch (e) {
      console.error("Failed to fetch stats", e);
    }
  };

  const fetchAllVerbs = async () => {
    try {
      const res = await fetch('/api/verbs');
      const data = await res.json();
      setAllVerbs(data.verbs || []);
    } catch (e) {
      console.error("Failed to fetch verbs", e);
    }
  };

  const handleAddVerb = async (e) => {
    e.preventDefault();
    try {
      const verbToAdd = { ...newVerb, type: selectedType };
      const res = await fetch('/api/add_verb', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(verbToAdd)
      });
      const data = await res.json();

      if (data.status === 'added') {
        const addAnother = confirm(`✅ 成功添加: ${newVerb.base_form} → ${newVerb.past_tense}\n\n是否继续添加下一个单词？`);
        setNewVerb({ base_form: '', past_tense: '', type: 'irregular' });
        setSelectedType('irregular');
        fetchAllVerbs(); // Refresh verb list
        fetchStats(); // Refresh stats
        if (!addAnother) {
          setShowAddWord(false);
        }
      } else if (data.status === 'exists') {
        alert(`⚠️ ${data.message}`);
      }
    } catch (e) {
      console.error("Failed to add verb", e);
      alert('❌ 添加失败，请重试');
    }
  };

  const handleImportElementary = async () => {
    if (!confirm('确定要导入80+个小学高频动词吗？')) return;

    try {
      const res = await fetch('/api/import_elementary', { method: 'POST' });
      const data = await res.json();
      alert(`✅ 成功导入 ${data.imported} 个新动词！`);
      fetchStats();
      fetchAllVerbs();
    } catch (e) {
      console.error("Failed to import", e);
      alert('❌ 导入失败');
    }
  };

  const handleResetHistory = async () => {
    if (!confirm('⚠️ 确定要重置学习历史吗？\n\n这将清除所有学习进度，但保留词汇表。\n所有单词将回到"未练习"状态。')) {
      return;
    }

    try {
      const res = await fetch('/api/reset_history', { method: 'POST' });
      const data = await res.json();
      alert(`✅ ${data.message}\n\n学习历史已重置，可以重新开始练习！`);
      fetchStats();
      fetchQuiz();
    } catch (e) {
      console.error("Failed to reset history", e);
      alert('❌ 重置失败');
    }
  };

  const handleFactoryReset = async () => {
    if (!confirm('⚠️⚠️⚠️ 危险操作：确定要恢复出厂设置吗？\n\n这将删除：\n• 所有自定义单词\n• 所有学习进度\n• 所有导入的单词\n\n仅保留默认的30个单词。\n\n此操作不可撤销！')) {
      return;
    }

    // Second confirmation
    if (!confirm('最后确认：真的要删除所有数据吗？')) {
      return;
    }

    try {
      const res = await fetch('/api/factory_reset', { method: 'POST' });
      const data = await res.json();
      alert(`✅ ${data.message}\n\n已删除 ${data.verbs_deleted} 个单词\n已重新加载 ${data.verbs_reloaded} 个默认单词\n\n现在可以重新开始学习！`);
      // Refresh all data
      await fetchStats();
      await fetchAllVerbs();
      await fetchQuiz();
      // Return to main quiz view
      setShowStats(false);
    } catch (e) {
      console.error("Failed to factory reset", e);
      alert('❌ 重置失败');
    }
  };

  useEffect(() => {
    fetchQuiz();
    fetchStats();
    fetchAllVerbs();
  }, []);

  // Update stats when switching to stats page
  useEffect(() => {
    if (showStats) {
      fetchStats();
    }
  }, [showStats]);

  const handleAnswer = async (selectedOption) => {
    if (!quiz || feedback) return;

    const isCorrect = selectedOption === quiz.correct_option;
    setFeedback(isCorrect ? 'correct' : 'wrong');

    // 提交结果给后端 (艾宾浩斯记录)
    await fetch('/api/submit', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ verb_id: quiz.verb_id, is_correct: isCorrect })
    });

    // Increment question count
    setQuestionCount(prev => prev + 1);

    // Fetch updated stats
    await fetchStats();

    // 延迟 1.5秒后加载下一题
    setTimeout(() => {
      fetchQuiz();
    }, 1500);
  };

  // Handle input change with autocomplete
  const handleBaseFormChange = (value) => {
    setNewVerb({...newVerb, base_form: value});

    // Filter suggestions
    if (value.length > 0) {
      const filtered = allVerbs
        .filter(v => v.base_form.toLowerCase().startsWith(value.toLowerCase()))
        .slice(0, 5);
      setSuggestions(filtered);
    } else {
      setSuggestions([]);
    }
  };

  const selectSuggestion = (verb) => {
    setNewVerb({ base_form: verb.base_form, past_tense: verb.past_tense, type: verb.type });
    setSuggestions([]);
    alert(`⚠️ 单词 "${verb.base_form}" 已存在于数据库中！`);
  };

  const handleDeleteVerb = async (verb) => {
    if (!confirm(`确定要删除单词 "${verb.base_form} → ${verb.past_tense}" 吗？\n\n删除后相关的学习进度也会被清除。`)) {
      return;
    }

    try {
      const res = await fetch(`/api/verb/${verb.id}`, { method: 'DELETE' });
      const data = await res.json();

      if (data.status === 'success') {
        alert(`✅ ${data.message}`);
        fetchAllVerbs();
        fetchStats();
      } else {
        alert(`❌ ${data.message}`);
      }
    } catch (e) {
      console.error("Failed to delete verb", e);
      alert('❌ 删除失败，请重试');
    }
  };

  const handleEditVerb = (verb) => {
    setEditingVerb(verb);
    setEditForm({ base_form: verb.base_form, past_tense: verb.past_tense, type: verb.type });
  };

  const handleUpdateVerb = async (e) => {
    e.preventDefault();

    try {
      const res = await fetch(`/api/verb/${editingVerb.id}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(editForm)
      });
      const data = await res.json();

      if (data.status === 'success') {
        alert(`✅ ${data.message}\n\n注意：学习进度已重置`);
        setEditingVerb(null);
        fetchAllVerbs();
        fetchStats();
      } else {
        alert(`❌ ${data.message}`);
      }
    } catch (e) {
      console.error("Failed to update verb", e);
      alert('❌ 更新失败，请重试');
    }
  };

  if (loading && !quiz) return <div className="card">Loading... 🚀</div>;

  // Edit Verb Modal
  if (editingVerb) {
    return (
      <div className="App">
        <h1 style={{textAlign:'center', color:'#6b7280'}}>✏️ 编辑单词</h1>
        <div className="card">
          <form onSubmit={handleUpdateVerb}>
            <div style={{marginBottom: '15px'}}>
              <label style={{display: 'block', marginBottom: '5px'}}>原型 (Base Form):</label>
              <input
                type="text"
                value={editForm.base_form}
                onChange={(e) => setEditForm({...editForm, base_form: e.target.value})}
                placeholder="例如: sing"
                required
                style={{width: '100%', padding: '8px', fontSize: '16px'}}
              />
            </div>
            <div style={{marginBottom: '15px'}}>
              <label style={{display: 'block', marginBottom: '5px'}}>过去式 (Past Tense):</label>
              <input
                type="text"
                value={editForm.past_tense}
                onChange={(e) => setEditForm({...editForm, past_tense: e.target.value})}
                placeholder="例如: sang"
                required
                style={{width: '100%', padding: '8px', fontSize: '16px'}}
              />
            </div>
            <div style={{marginBottom: '15px'}}>
              <label style={{display: 'block', marginBottom: '8px'}}>动词类型:</label>
              <div style={{display: 'flex', gap: '15px'}}>
                <label style={{display: 'flex', alignItems: 'center', cursor: 'pointer'}}>
                  <input
                    type="radio"
                    name="editVerbType"
                    value="irregular"
                    checked={editForm.type === 'irregular'}
                    onChange={(e) => setEditForm({...editForm, type: e.target.value})}
                    style={{marginRight: '5px'}}
                  />
                  <span>不规则动词 (Irregular)</span>
                </label>
                <label style={{display: 'flex', alignItems: 'center', cursor: 'pointer'}}>
                  <input
                    type="radio"
                    name="editVerbType"
                    value="regular"
                    checked={editForm.type === 'regular'}
                    onChange={(e) => setEditForm({...editForm, type: e.target.value})}
                    style={{marginRight: '5px'}}
                  />
                  <span>规则动词 (Regular)</span>
                </label>
              </div>
            </div>
            <div style={{
              padding: '10px',
              backgroundColor: '#fef3c7',
              borderRadius: '4px',
              marginBottom: '15px',
              fontSize: '14px',
              color: '#92400e'
            }}>
              ⚠️ 注意：修改单词后，相关的学习进度将被重置
            </div>
            <div style={{display: 'flex', gap: '10px', marginTop: '20px'}}>
              <button type="submit" className="option-btn" style={{flex: 1, backgroundColor: '#3b82f6'}}>
                ✓ 保存修改
              </button>
              <button type="button" className="option-btn" onClick={() => setEditingVerb(null)} style={{flex: 1}}>
                ✕ 取消
              </button>
            </div>
          </form>
        </div>
      </div>
    );
  }

  // Congratulations Modal
  if (showCongrats) {
    return (
      <div className="App">
        <h1 style={{textAlign:'center', color:'#6b7280'}}>🎉 恭喜！</h1>
        <div className="card">
          <div style={{textAlign: 'center', padding: '20px'}}>
            <div style={{fontSize: '48px', marginBottom: '20px'}}>🏆</div>
            <h2 style={{color: '#10b981', marginBottom: '15px'}}>太棒了！</h2>
            <p style={{fontSize: '18px', marginBottom: '20px'}}>
              你已经完成了前5个单词的练习！
            </p>
            <p style={{fontSize: '16px', color: '#6b7280', marginBottom: '30px'}}>
              想要学习更多单词吗？点击下方按钮查看统计页面，
              你可以导入80+个小学高频动词继续练习！
            </p>
            <div style={{display: 'flex', gap: '10px', flexDirection: 'column'}}>
              <button
                className="option-btn"
                onClick={() => {
                  setShowCongrats(false);
                  setShowStats(true);
                }}
                style={{backgroundColor: '#3b82f6', fontSize: '16px', padding: '12px'}}
              >
                📊 查看统计 & 导入更多单词
              </button>
              <button
                className="option-btn"
                onClick={() => setShowCongrats(false)}
                style={{fontSize: '16px', padding: '12px'}}
              >
                继续练习
              </button>
            </div>
          </div>
        </div>
      </div>
    );
  }

  // Add Word Modal
  if (showAddWord) {
    return (
      <div className="App">
        <h1 style={{textAlign:'center', color:'#6b7280'}}>➕ 添加新单词</h1>
        <div className="card">
          {/* Toggle to show existing words */}
          <div style={{marginBottom: '15px', textAlign: 'center'}}>
            <button
              onClick={() => setShowVerbList(!showVerbList)}
              className="option-btn"
              style={{backgroundColor: '#f3f4f6', color: '#374151', padding: '8px 16px', fontSize: '14px'}}
            >
              {showVerbList ? '📝 添加新单词' : '📚 查看现有单词 (' + allVerbs.length + ')'}
            </button>
          </div>

          {showVerbList ? (
            // Existing words list
            <div style={{maxHeight: '400px', overflowY: 'auto', marginBottom: '15px'}}>
              <table style={{width: '100%', borderCollapse: 'collapse', fontSize: '14px'}}>
                <thead>
                  <tr style={{backgroundColor: '#f3f4f6', position: 'sticky', top: 0}}>
                    <th style={{padding: '8px', textAlign: 'left', borderBottom: '2px solid #e5e7eb'}}>原型</th>
                    <th style={{padding: '8px', textAlign: 'left', borderBottom: '2px solid #e5e7eb'}}>过去式</th>
                    <th style={{padding: '8px', textAlign: 'left', borderBottom: '2px solid #e5e7eb'}}>类型</th>
                    <th style={{padding: '8px', textAlign: 'center', borderBottom: '2px solid #e5e7eb'}}>操作</th>
                  </tr>
                </thead>
                <tbody>
                  {allVerbs.map((verb, idx) => (
                    <tr key={idx} style={{borderBottom: '1px solid #f3f4f6'}}>
                      <td style={{padding: '8px'}}>{verb.base_form}</td>
                      <td style={{padding: '8px'}}>{verb.past_tense}</td>
                      <td style={{padding: '8px'}}>
                        <div style={{display: 'flex', gap: '4px', flexWrap: 'wrap'}}>
                          <span style={{
                            padding: '2px 8px',
                            borderRadius: '4px',
                            fontSize: '12px',
                            backgroundColor: verb.type === 'irregular' ? '#fef3c7' :
                                           verb.type === 'regular' ? '#dbeafe' : '#e5e7eb',
                            color: '#374151'
                          }}>
                            {verb.type}
                          </span>
                          <span style={{
                            padding: '2px 8px',
                            borderRadius: '4px',
                            fontSize: '12px',
                            backgroundColor: verb.source === 'custom' ? '#fce7f3' : '#d1fae5',
                            color: '#374151'
                          }}>
                            {verb.source === 'custom' ? '自定义' : '内置'}
                          </span>
                        </div>
                      </td>
                      <td style={{padding: '8px', textAlign: 'center'}}>
                        {verb.source === 'custom' ? (
                          <div style={{display: 'flex', gap: '5px', justifyContent: 'center'}}>
                            <button
                              onClick={() => handleEditVerb(verb)}
                              style={{
                                padding: '4px 8px',
                                fontSize: '12px',
                                backgroundColor: '#3b82f6',
                                color: 'white',
                                border: 'none',
                                borderRadius: '4px',
                                cursor: 'pointer'
                              }}
                              onMouseEnter={(e) => e.target.style.backgroundColor = '#2563eb'}
                              onMouseLeave={(e) => e.target.style.backgroundColor = '#3b82f6'}
                            >
                              ✏️ 编辑
                            </button>
                            <button
                              onClick={() => handleDeleteVerb(verb)}
                              style={{
                                padding: '4px 8px',
                                fontSize: '12px',
                                backgroundColor: '#ef4444',
                                color: 'white',
                                border: 'none',
                                borderRadius: '4px',
                                cursor: 'pointer'
                              }}
                              onMouseEnter={(e) => e.target.style.backgroundColor = '#dc2626'}
                              onMouseLeave={(e) => e.target.style.backgroundColor = '#ef4444'}
                            >
                              🗑️ 删除
                            </button>
                          </div>
                        ) : (
                          <span style={{color: '#9ca3af', fontSize: '12px'}}>不可编辑</span>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            // Add new word form
            <form onSubmit={handleAddVerb}>
              <div style={{marginBottom: '15px', position: 'relative'}}>
                <label style={{display: 'block', marginBottom: '5px'}}>原型 (Base Form):</label>
                <input
                  type="text"
                  value={newVerb.base_form}
                  onChange={(e) => handleBaseFormChange(e.target.value)}
                  placeholder="例如: sing"
                  required
                  style={{width: '100%', padding: '8px', fontSize: '16px'}}
                  autoComplete="off"
                />
                {/* Autocomplete suggestions */}
                {suggestions.length > 0 && (
                  <div style={{
                    position: 'absolute',
                    top: '100%',
                    left: 0,
                    right: 0,
                    backgroundColor: 'white',
                    border: '1px solid #e5e7eb',
                    borderRadius: '4px',
                    marginTop: '2px',
                    maxHeight: '150px',
                    overflowY: 'auto',
                    zIndex: 1000,
                    boxShadow: '0 2px 4px rgba(0,0,0,0.1)'
                  }}>
                    {suggestions.map((verb, idx) => (
                      <div
                        key={idx}
                        onClick={() => selectSuggestion(verb)}
                        style={{
                          padding: '8px',
                          cursor: 'pointer',
                          borderBottom: idx < suggestions.length - 1 ? '1px solid #f3f4f6' : 'none',
                          ':hover': {backgroundColor: '#f3f4f6'}
                        }}
                        onMouseEnter={(e) => e.target.style.backgroundColor = '#f3f4f6'}
                        onMouseLeave={(e) => e.target.style.backgroundColor = 'white'}
                      >
                        <strong>{verb.base_form}</strong> → {verb.past_tense}
                        <span style={{color: '#6b7280', fontSize: '12px', marginLeft: '8px'}}>
                          ({verb.type})
                        </span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
              <div style={{marginBottom: '15px'}}>
                <label style={{display: 'block', marginBottom: '5px'}}>过去式 (Past Tense):</label>
                <input
                  type="text"
                  value={newVerb.past_tense}
                  onChange={(e) => setNewVerb({...newVerb, past_tense: e.target.value})}
                  placeholder="例如: sang"
                  required
                  style={{width: '100%', padding: '8px', fontSize: '16px'}}
                />
              </div>
              <div style={{marginBottom: '15px'}}>
                <label style={{display: 'block', marginBottom: '8px'}}>动词类型:</label>
                <div style={{display: 'flex', gap: '15px'}}>
                  <label style={{display: 'flex', alignItems: 'center', cursor: 'pointer'}}>
                    <input
                      type="radio"
                      name="verbType"
                      value="irregular"
                      checked={selectedType === 'irregular'}
                      onChange={(e) => setSelectedType(e.target.value)}
                      style={{marginRight: '5px'}}
                    />
                    <span>不规则动词 (Irregular)</span>
                  </label>
                  <label style={{display: 'flex', alignItems: 'center', cursor: 'pointer'}}>
                    <input
                      type="radio"
                      name="verbType"
                      value="regular"
                      checked={selectedType === 'regular'}
                      onChange={(e) => setSelectedType(e.target.value)}
                      style={{marginRight: '5px'}}
                    />
                    <span>规则动词 (Regular)</span>
                  </label>
                </div>
              </div>
              <div style={{display: 'flex', gap: '10px', marginTop: '20px'}}>
                <button type="submit" className="option-btn" style={{flex: 1, backgroundColor: '#10b981'}}>
                  ✓ 添加
                </button>
                <button type="button" className="option-btn" onClick={() => {
                  setShowAddWord(false);
                  setSuggestions([]);
                }} style={{flex: 1}}>
                  ✕ 取消
                </button>
              </div>
            </form>
          )}

          {showVerbList && (
            <button
              className="option-btn"
              onClick={() => setShowAddWord(false)}
              style={{width: '100%', marginTop: '10px'}}
            >
              ← 返回
            </button>
          )}
        </div>
      </div>
    );
  }

  // Stats Modal
  if (showStats) {
    return (
      <div className="App">
        <h1 style={{textAlign:'center', color:'#6b7280'}}>📊 学习统计</h1>
        <div className="card">
          <div style={{textAlign: 'left', fontSize: '18px'}}>
            <p>📚 总单词数: <strong>{stats?.total_verbs || 0}</strong></p>
            <p>📝 规则动词: <strong>{stats?.regular || 0}</strong></p>
            <p>⚡ 不规则动词: <strong>{stats?.irregular || 0}</strong></p>
            <hr style={{margin: '15px 0', border: 'none', borderTop: '1px solid #e5e7eb'}} />
            <p>🔧 内置单词: <strong>{stats?.builtin || 0}</strong></p>
            <p>✏️ 自定义单词: <strong>{stats?.custom || 0}</strong></p>
            <hr style={{margin: '15px 0', border: 'none', borderTop: '1px solid #e5e7eb'}} />
            <p>✅ 已练习: <strong>{stats?.practiced || 0}</strong></p>
            <p>📘 未练习: <strong>{stats?.unpracticed || 0}</strong></p>
            <p>⏰ 待复习: <strong>{stats?.due_for_review || 0}</strong></p>
            {stats?.level_distribution && Object.keys(stats.level_distribution).length > 0 && (
              <div style={{marginTop: '10px', fontSize: '14px', color: '#6b7280'}}>
                <p>熟练度分布:</p>
                <ul style={{marginLeft: '20px'}}>
                  {Object.entries(stats.level_distribution).sort((a, b) => Number(a[0]) - Number(b[0])).map(([level, count]) => (
                    <li key={level}>Level {level}: {count} 个单词</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
          <div style={{marginTop: '20px'}}>
            <button
              className="option-btn"
              onClick={handleImportElementary}
              style={{width: '100%', marginBottom: '10px', backgroundColor: '#3b82f6'}}
            >
              📥 导入小学高频词 (77个)
            </button>
            <hr style={{margin: '15px 0', border: 'none', borderTop: '1px solid #e5e7eb'}} />
            <button
              className="option-btn"
              onClick={handleResetHistory}
              style={{width: '100%', marginBottom: '10px', backgroundColor: '#f59e0b', color: 'white'}}
            >
              🔄 重置学习历史
            </button>
            <button
              className="option-btn"
              onClick={handleFactoryReset}
              style={{width: '100%', marginBottom: '10px', backgroundColor: '#ef4444', color: 'white'}}
            >
              ⚠️ 恢复出厂设置
            </button>
            <hr style={{margin: '15px 0', border: 'none', borderTop: '1px solid #e5e7eb'}} />
            <button
              className="option-btn"
              onClick={() => setShowStats(false)}
              style={{width: '100%'}}
            >
              ← 返回练习
            </button>
          </div>
        </div>
      </div>
    );
  }

  // Main Quiz View
  return (
    <div className="App">
      <h1 style={{textAlign:'center', color:'#6b7280'}}>🌟 动词变变变 🌟</h1>

      {/* Action Buttons */}
      <div style={{display: 'flex', gap: '10px', justifyContent: 'center', marginBottom: '20px'}}>
        <button
          className="option-btn"
          onClick={() => {
            setShowAddWord(true);
            fetchAllVerbs();
          }}
          style={{padding: '8px 16px', fontSize: '14px'}}
        >
          ➕ 添加单词
        </button>
        <button
          className="option-btn"
          onClick={() => setShowStats(true)}
          style={{padding: '8px 16px', fontSize: '14px'}}
        >
          📊 统计
        </button>
      </div>

      <div className="card">
        <p>请选择正确的过去式：</p>
        <div className="verb-title">{quiz?.base_form}</div>

        <div className="options">
          {quiz?.options.map((opt, idx) => (
            <button
              key={idx}
              className="option-btn"
              onClick={() => handleAnswer(opt)}
              style={{
                backgroundColor: feedback && opt === quiz.correct_option ? '#d1fae5' :
                                 feedback === 'wrong' && opt !== quiz.correct_option ? '#fee2e2' : ''
              }}
            >
              {opt}
            </button>
          ))}
        </div>

        {feedback === 'correct' && <div className="feedback correct">🎉 太棒了！答对了！</div>}
        {feedback === 'wrong' && (
          <div className="feedback wrong">
            😅 哎呀，正确答案是: {quiz.correct_option}
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
