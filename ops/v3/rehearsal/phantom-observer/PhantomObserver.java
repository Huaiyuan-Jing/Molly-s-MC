package molly.rehearsal;

import com.mojang.logging.LogUtils;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Phantom;
import net.minecraft.world.entity.player.Player;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.EntityLeaveLevelEvent;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.tick.EntityTickEvent;
import org.slf4j.Logger;

/** Rehearsal only. Event listeners never change the event or the observed entities. */
@Mod("molly_phantom_probe")
public final class PhantomObserver {
    private static final Logger LOG = LogUtils.getLogger();
    private static final ResourceLocation HORDE = ResourceLocation.fromNamespaceAndPath("hordes", "horde_range");

    public PhantomObserver() {
        NeoForge.EVENT_BUS.addListener(this::tick);
        NeoForge.EVENT_BUS.addListener(this::hit);
        NeoForge.EVENT_BUS.addListener(this::death);
        NeoForge.EVENT_BUS.addListener(this::leave);
    }

    private static String type(Entity entity) {
        return entity == null ? "none" : BuiltInRegistries.ENTITY_TYPE.getKey(entity.getType()).toString();
    }

    private static boolean horde(Phantom phantom) {
        var range = phantom.getAttribute(Attributes.FOLLOW_RANGE);
        return range != null && range.getModifier(HORDE) != null;
    }

    private void tick(EntityTickEvent.Post event) {
        if (!(event.getEntity() instanceof Phantom p) || !(p.level() instanceof ServerLevel level)) return;
        if (!horde(p) || (p.tickCount > 3 && p.tickCount % 5 != 0)) return;
        var player = level.getNearestPlayer(p.getX(), p.getY(), p.getZ(), -1, false);
        var target = p.getTarget();
        LOG.info("PHOBS track id={} t={} age={} x={} y={} z={} target={} dist={} sight={} hp={}",
                p.getId(), level.getGameTime(), p.tickCount, p.getX(), p.getY(), p.getZ(),
                type(target), player == null ? -1 : p.distanceTo(player),
                player != null && p.hasLineOfSight(player), p.getHealth());
    }

    private void hit(LivingDamageEvent.Post event) {
        damage("hit", event.getEntity(), event.getSource(), event.getNewDamage());
    }

    private void death(LivingDeathEvent event) {
        damage("death", event.getEntity(), event.getSource(), 0);
    }

    private void damage(String kind, Entity victim, DamageSource source, float amount) {
        if (!(victim.level() instanceof ServerLevel level)) return;
        Entity owner = source.getEntity(), direct = source.getDirectEntity();
        if (!(victim instanceof Phantom) && !(victim instanceof Player && owner instanceof Phantom)) return;
        LOG.info("PHOBS {} id={} t={} victim={} source={} direct={} owner={} ownerId={} amount={}",
                kind, victim instanceof Player ? -1 : victim.getId(), level.getGameTime(), type(victim),
                source.getMsgId(), type(direct), type(owner), owner instanceof Phantom ? owner.getId() : -1, amount);
    }

    private void leave(EntityLeaveLevelEvent event) {
        if (event.getEntity() instanceof Phantom p && event.getLevel() instanceof ServerLevel level) {
            LOG.info("PHOBS leave id={} t={} reason={} hp={} y={}", p.getId(), level.getGameTime(),
                    p.getRemovalReason(), p.getHealth(), p.getY());
        }
    }
}
