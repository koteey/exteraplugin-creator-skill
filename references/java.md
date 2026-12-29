11. REFLECTION AND XPOSED
=========================

hook_utils:
find_class(class_name) -> Java Class or None.
get_private_field(obj, field_name) -> value or None; searches the class hierarchy.
set_private_field(obj, field_name, new_value) -> bool.
get_static_private_field(clazz, field_name) -> value or None.
set_static_private_field(clazz, field_name, new_value) -> bool.
Check None, exact types, exceptions, and field availability in the target build.
find_class already returns Class. NEVER use result.getClass().getDeclaredMethod(...): that reflects on java.lang.Class rather than the target class.
result.getDeclaredMethod(name, exact_arg_classes); setAccessible(True).
getDeclaredConstructor(exact_arg_classes); setAccessible(True).
Primitive int/long/boolean are not equivalent to java.lang.Integer/Long/Boolean wrappers. Use exact primitive type objects or .TYPE according to the actual signature.

MethodHook: before_hooked_method(param), after_hooked_method(param).
MethodReplacement: replace_hooked_method(param) returns the complete replacement.
Functional: self.hook_method(method, before=callable, after=callable); the SDK uses BaseHook.
param.thisObject: receiver, None for static methods.
param.args: mutable arguments.
param.method: Method/Constructor.
param.getResult(): after the original method.
param.setResult(value): sets the result; in before it skips the original.
self.hook_method(method, hook_instance, priority=...): retain the unhook object.
self.hook_all_methods(clazz, method_name, hook_instance) -> list.
self.hook_all_constructors(clazz, hook_instance) -> list.
self.unhook_method(unhook_object); the host automatically removes hooks on unload.
Choose a specific overload rather than hook_all_methods unless necessary.
Replacement returns: None for void, bool/int/float for compatible primitives, compatible objects for reference types. Never return a string from a boolean method.

Filters from base_plugin: HookFilter, hook_filters.
@hook_filters(...) for class callbacks; before_filters=[...], after_filters=[...] for functional hooks.
Complete documented helper list in the source prompt:
RESULT_IS_NULL, RESULT_IS_TRUE, RESULT_IS_FALSE, RESULT_NOT_NULL
ResultIsInstanceOf(clazz), ResultEqual(value), ResultNotEqual(value)
ArgumentIsNull(index), ArgumentNotNull(index), ArgumentIsFalse(index), ArgumentIsTrue(index)
ArgumentIsInstanceOf(index, clazz), ArgumentEqual(index, value), ArgumentNotEqual(index, value)
Condition(condition, object=None), Or(*filters).
Condition uses MVEL; do not substitute a Python expression without verification.
On unknown versions, disable only the affected feature with a clear warning, rather than breaking the client. Do not promise universal compatibility for private Java members.



12. CLASS PROXY: MANAGED DSL AND JAVA MODIFIERS
===============================================

from extera_utils.classes import Base, java_subclass, joverride, joverload, jmethod, jMVELmethod, jMVELoverride, jclassbuilder, jfield, jgetmethod, jsetmethod, jconstructor, jpreconstructor.
Aliases jmvelmethod/jmveloverride are supported.
DexMaker creates a real Java subclass. Base is NOT BasePlugin; their roles differ.
@java_subclass(JavaClass, Interface1, ..., methods=..., constructors=..., custom_name=...)
Alternatively MySubclass.bind(JavaClass, interfaces..., custom_name=...). custom_name requires version code >=66690; names are sanitized.
MySubclass.java_class() returns the generated Java class.
MySubclass.new_instance(*java_ctor_args, init_args=[...]) returns a PYTHON PEER.
peer.java or peer.this is the raw Java instance. Pass peer.java to Java APIs.
new_java_instance(...) returns the raw Java instance directly.
from_java(raw) returns the peer, the same object if it exists, or None after jrelease.
Final classes cannot be subclassed. Constructors and overloads must exist and match exactly.

@joverride() overrides the same name; @joverride("javaName") uses a different Python name.
@joverload("setValue", ["int"]) and ["java.lang.String"] select explicit overloads.
super().python_override_name(...) calls the Java parent implementation; use super for joverride/joverload, not arbitrary unmarked methods.
Types: primitive names void/boolean/byte/char/short/int/long/float/double, fully qualified Java names, jclass results, primitive type objects.
@jmethod("debugLabel", "java.lang.String", ["int"]) creates a new Java method; @jmethod(return_type, arg_types) and annotation inference are allowed, but explicit types are safer.
jfield("int", default=0) is a real Java field accessible through a peer attribute.
jfield("boolean", default=False, methods=[jgetmethod("isShadow"), jsetmethod("setShadow")]) generates Java-only accessors without Python calls; may override a matching parent getter.
jMVELmethod(return_type=..., arguments=[("name", "type")], code=...) defines a Java/MVEL body.
jMVELoverride(arguments=..., code=...) defines an MVEL override.
MVEL context: root Java instance, java, python/py/self peer, args Object[], argc, arg0..., named arguments; overrides have SUPER_<methodName>(...). Keep hot-path bodies small.
jclassbuilder modifies DexMaker before finalization/loading; do not invent its internals.

Initialization order: matched jpreconstructor -> Java parent constructor -> Python __init__ -> matched jconstructor -> on_post_init.
jpreconstructor(cls, ...) returns None for unchanged args, a replacement list/tuple, or a single value for a one-argument constructor.
jconstructor(self, ...) runs after the Java object exists.
init_args separates Python initialization values from the Java constructor signature.
A peer may fall back to Java attribute lookup. Do not cache self.java in your own field or create self -> callback -> Java instance -> self cycles.
jrelease() severs the link; Java survives and overrides behave as the base implementation. on_release runs while the link still exists.
PyObj.create(value) is an opaque Python payload for Java-facing adapters, unnecessary for ordinary subclasses.

Chaquopy-fork modifiers are available on Java objects/classes without extra wrappers:
Persistent: JUseGetterAndSetter/JGS, JNotUseGetterAndSetter/JNGS; JAccessAll/JA, JNotAccessAll/JNA.
Chain-scoped: JIgnoreResult/JIR, JNotIgnoreResult/JNIR; JSafe/JS, JNotSafe/JNS.
Defaults: getter/setter on, access-all off, safe off, ignore-result off.
obj.title may use getTitle(), obj.title=value may use setTitle(); JNGS disables accessor preference.
JA exposes nonpublic declared fields/methods/nested classes. JNA restores normal access.
obj.JIR.setTitle(...).requestLayout().invalidate() invokes every method on the original receiver; JNIR restores normal results.
obj.JS.info.details.title propagates safely through returned Java objects and None; missing values return java.JNone.
JNone is falsy and swallows accesses/calls; compare using is JNone, and do not treat it as a valid value.
Restore persistent flags after local use. These convenience modifiers do not replace exact-signature reflection.
For a simple interface prefer an existing listener wrapper/dynamic_proxy over generating a complete subclass.
